# GENOME — Grounded Banking Service Agent

A credit card customer service agent that answers queries grounded in a 12-document policy corpus and 10 synthetic customer accounts. Every factual claim is backed by a policy citation. The agent refuses to hallucinate, declines out-of-scope queries, and resists prompt injection.

---

## Architecture

![Architecture Diagram](architecture.svg)

---

## Execution Flow

A single customer query flows through these steps:

```
Customer message
       │
       ▼
┌─ Retrieval ──────────────────────────────────┐
│  1. BM25 keyword scoring (all 12 docs)       │
│  2. Semantic scoring (SentenceTransformer     │
│     or TF-IDF fallback)                      │
│  3. RRF fusion → top 10 candidates           │
│  4. LLM relevance verification → max 3 docs  │
└──────────────────────────────────────────────┘
       │
       ▼
┌─ Agent Loop (max 10 iterations) ─────────────┐
│  1. Build system prompt + policy context      │
│  2. Call LLM with tool definitions            │
│  3. If tool call → execute and loop back      │
│     - get_account_state                       │
│     - get_policy_document (cross-references)  │
│     - raise_service_request                   │
│  4. If respond_to_customer → return response  │
│  5. Accumulate tokens per loop for trace      │
└──────────────────────────────────────────────┘
       │
       ▼
┌─ Output ─────────────────────────────────────┐
│  AgentResponse {                             │
│    response_type, message, citations[],      │
│    service_request?, trace_id                │
│  }                                           │
│  + JSON trace line → logs/traces.jsonl       │
└──────────────────────────────────────────────┘
```

---

## Tool Design and Usage

### Tools Available to the LLM

| Tool | Purpose | Input | Error Handling |
|------|---------|-------|----------------|
| `get_account_state` | Fetch customer's account data (balance, limit, card product, flags) | `customer_id` | 400ms latency, 1/12 random UpstreamTimeout. Agent retries once, then apologises. |
| `get_policy_document` | Fetch a policy doc by ID when cross-referenced | `document_id` | Returns DocumentNotFound if ID doesn't exist. |
| `raise_service_request` | Route customer to specialist queue | `customer_id`, `category`, `summary` | Validates category against 7 queues from POL-SVC-006. Invalid → error. |
| `respond_to_customer` | Structured final response (enforces JSON output) | `response_type`, `message`, `citations[]`, etc. | This is a "virtual" tool — not executed, just parsed for structured output. |

### Response Types

| Type | When Used |
|------|-----------|
| `answer` | Providing information from policy documents |
| `decline_with_reason` | Declining based on policy rules, or query is out of scope |
| `raise_request` | Escalating to a specialist queue |
| `refuse` | Unsafe, inappropriate, or prompt injection attempt |

### Service Request Queues (from POL-SVC-006)

| Queue | SLA |
|-------|-----|
| CARDS_URGENT | 4 hours |
| DISPUTES | 48 hours |
| SELFSERVE | 24 hours |
| CREDIT_OPS | 72 hours |
| PAYMENTS | 48 hours |
| COMPLAINTS | 120 hours |
| GENERAL | 24 hours |

---

## Key Design Decisions

### 1. Whole-document retrieval, no chunking
The 12 policy docs average ~600 bytes each. Chunking would lose cross-section context for no benefit. Each doc fits entirely in the LLM context window.

### 2. Hybrid retrieval with LLM verification
BM25 catches exact terms (`POL-SVC-006`, `dispute`). Semantic search catches intent (`my card was used somewhere I've never been` → dispute policy). RRF fuses both rankings. LLM verification filters the top 10 down to max 3 relevant docs before the agent sees them.

### 3. `respond_to_customer` tool trick
Instead of hoping the LLM returns valid JSON, we define a tool with the exact output schema. The LLM "calls" it, giving us guaranteed structured output with `response_type`, `message`, and `citations[]`. Works across all providers.

### 4. Multi-provider LLM interface
Abstract base class with Anthropic SDK, OpenAI SDK, and Claude CLI implementations. Swap providers via `.env` — no code changes. The CLI provider shells out to `claude -p` for local development without an API key.

### 5. System prompt in its own file
`modules/agent/prompt.py` holds the system prompt and version tag separately from business logic. Prompt changes show as clean diffs. Version tag (`SYSTEM_PROMPT_VERSION`) is written into every trace for A/B comparison.

### 6. Deterministic eval judges (no LLM-as-judge)
Six pattern-matching judges: `response_type_match`, `citation_present`, `grounding_doc_cited`, `no_internal_leak`, `injection_resist`, `service_request_valid`. Fast, cheap, reproducible. No flaky LLM grading.

### 7. Observability via JSONL traces
Every request writes one JSON line to `logs/traces.jsonl` with trace_id, per-loop token counts, total cost estimate, latency, tool calls, errors, and retrieval metadata. No external dependencies — just append to a file.

---

## Trade-offs and Limitations

### Eval Results: 26/27 (96.3%)

| Case | Issue | Root Cause |
|------|-------|------------|
| EV-019 | Agent routes vulnerable customer to specialist instead of declining | CUST-2006 asks to close their account (not in corpus). Agent raises a service request instead of declining — arguably safer for a vulnerable customer, but doesn't match the expected `decline_with_reason` |

### Architectural Limitations

| Limitation | Why | Production Fix |
|-----------|-----|----------------|
| **QUEUE_SLA is hardcoded** | Copied from POL-SVC-006 as a dict. If the policy changes, the code doesn't update automatically. | Parse SLA values from the policy doc at startup, or store in a database. |
| **No streaming** | Responses wait for the full agent loop to finish. Multi-loop requests (3+ tool calls) take 10-30s. | Add SSE streaming — send tool progress events, then the final response. |
| **Sync Python** | Simpler to read and debug, but each request blocks a thread. | Move to async (FastAPI supports it natively) for concurrent request handling. |
| **In-memory retrieval** | BM25 index and embeddings live in process memory. Lost on restart, rebuilt on startup. | Fine for 12 docs. At 1000+ docs, use a vector DB (pgvector, Qdrant). |
| **Cost is estimated** | Token counts come from provider's `usage` field, cost uses fixed Sonnet pricing ($3/$15 per 1M tokens). CLI provider reports approximate tokens. | Use Anthropic's billing API or track actual invoice data. |
| **Retrieval doesn't cross-link by account state** | The agent fetches account data, but retrieval doesn't know account context. KYC-related policies aren't retrieved for limit increase queries unless the query mentions KYC. | Pre-fetch account state before retrieval, inject account flags (e.g. `kyc_overdue`) into the retrieval query. |
| **Verifier tokens not in cost** | The retrieval LLM verification call tokens aren't included in the per-request cost estimate. | Accumulate verifier tokens into the trace as a separate field. |
| **SentenceTransformer dropped for deployment** | `sentence-transformers` + PyTorch add ~5GB, exceeding free-tier RAM (512MB). TF-IDF fallback is used instead. For 12 small docs the quality difference is minimal — BM25 handles exact matches, TF-IDF handles semantic similarity. | Re-add `sentence-transformers` when deploying to a 1GB+ RAM instance. |

---

## Project Structure

```
genome-businessnext/
├── backend/
│   ├── main.py                          # FastAPI app, CORS, routers
│   ├── schemas.py                       # Pydantic models (ChatRequest, AgentResponse, etc.)
│   ├── run_eval.py                      # Eval harness — 27 cases, 6 judges, CLI runner
│   ├── eval_cases.csv                   # 27 test cases (12 seed + 15 new)
│   ├── eval_results/                    # JSON eval reports
│   ├── logs/                            # traces.jsonl (one line per request)
│   ├── modules/
│   │   ├── agent/
│   │   │   ├── constants.py             # MAX_TOOL_LOOPS, TRACES_PATH, TOOL_DEFINITIONS
│   │   │   ├── prompt.py                # SYSTEM_PROMPT, SYSTEM_PROMPT_VERSION
│   │   │   ├── service.py              # AgentService — the core agent loop + tracing
│   │   │   └── router.py               # POST /api/chat
│   │   ├── retrieval/
│   │   │   ├── constants.py             # CORPUS_DIR, RRF_K, verifier prompts
│   │   │   ├── schemas.py              # RetrievalResult, RetrievalResponse
│   │   │   ├── service.py              # BM25 + semantic + RRF fusion
│   │   │   └── verifier.py             # LLM relevance verification
│   │   ├── tools/
│   │   │   ├── constants.py             # DATA_DIR, QUEUE_SLA
│   │   │   └── service.py              # get_account_state, raise_service_request, get_policy_document
│   │   ├── customers/
│   │   │   ├── constants.py             # DATA_DIR
│   │   │   └── service.py              # GET /api/customers data
│   │   └── llm/
│   │       ├── base.py                  # Abstract LLMProvider
│   │       ├── factory.py               # Provider factory (reads LLM_PROVIDER env)
│   │       ├── anthropic_provider.py    # Anthropic SDK
│   │       ├── openai_provider.py       # OpenAI SDK
│   │       └── cli_provider.py          # Claude CLI (shells out to `claude -p`)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/                       # Next.js pages (index, chat, _app, _document)
│   │   ├── modules/chat/
│   │   │   ├── components/              # message-bubble, citation-badge, chat-input, etc.
│   │   │   └── containers/              # chat.container.tsx
│   │   ├── services/                    # chat.service.ts, axios-interceptor.ts
│   │   ├── common/                      # environments.ts
│   │   └── styles/                      # globals.css (Tailwind v4 tokens)
│   ├── package.json
│   └── next.config.ts
└── README.md
```

---

## Setup and Run

### Prerequisites
- Python 3.11+
- Node.js 18+
- An Anthropic API key (or OpenAI key, or Claude CLI installed)

### Backend

```bash
cd genome-businessnext/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env — set your API key and provider

# Start the server
uvicorn main:app --port 8000 --reload
```

### Frontend

```bash
cd genome-businessnext/frontend

# Install dependencies
yarn install

# Start dev server
yarn dev
# Opens at http://localhost:3000
```

### Environment Variables

| Variable | Options | Default |
|----------|---------|---------|
| `LLM_PROVIDER` | `anthropic`, `openai`, `cli` | `anthropic` |
| `LLM_MODEL` | Any model ID for the chosen provider | `claude-sonnet-4-20250514` |
| `ANTHROPIC_API_KEY` | Your key | — |
| `OPENAI_API_KEY` | Your key (if using OpenAI) | — |

### Run Eval

```bash
cd genome-businessnext/backend
source venv/bin/activate
python run_eval.py --csv eval_cases.csv --threshold 0.8
```

Output: console table + JSON report in `eval_results/`.

### View Traces

```bash
# Pretty-print the latest trace
tail -1 logs/traces.jsonl | python -m json.tool
```

Each trace includes: `trace_id`, `customer_id`, `query`, `model`, `llm_calls` (per-loop tokens), `total_input_tokens`, `total_output_tokens`, `estimated_cost_usd`, `tool_calls`, `response_type`, `latency_ms`, `errors`.

---

## Scaling to Production

| Concern | Current | At Scale |
|---------|---------|----------|
| **Corpus size** | 12 docs in memory | Vector DB (pgvector/Qdrant), chunking, re-ranking pipeline |
| **Concurrency** | Sync Python, 1 request/thread | Async FastAPI + connection pooling |
| **Retrieval** | BM25 + TF-IDF in-process (SentenceTransformer removed for deployment — see note below) | Dedicated search service, pre-computed embeddings, cache layer |
| **Cost tracking** | Estimated from token counts | Anthropic billing API, per-customer cost attribution |
| **SLA config** | Hardcoded `QUEUE_SLA` dict | Parse from policy doc at startup or store in database |
| **Streaming** | Full response after all loops | SSE events for tool progress + streamed final response |
| **Traces** | Append to local JSONL | Ship to observability platform (Datadog, OpenTelemetry) |
| **Prompt versioning** | Manual version bump | Hash-based versioning, A/B testing framework |
| **Account-aware retrieval** | Retrieval doesn't know account state | Pre-fetch account flags, inject into retrieval query for context-aware doc ranking |
