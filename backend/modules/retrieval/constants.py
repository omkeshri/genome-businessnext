from pathlib import Path

CORPUS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data" / "policy_corpus"
RRF_K = 60

VERIFY_PROMPT = """You are a document relevance classifier. Given a user query and a document, classify the document's relevance to the query.

Respond with ONLY valid JSON (no markdown fences):
{
  "relevance": "direct" | "partial" | "irrelevant",
  "evidence": "the specific passage from the document that answers the query, or empty string if irrelevant"
}

Rules:
- "direct": The document directly answers or addresses the user's query.
- "partial": The document contains related information but doesn't fully answer the query.
- "irrelevant": The document has no meaningful connection to the query.
- Extract evidence verbatim from the document. Do not infer or hallucinate information.
- If the document is marked as DRAFT or "Not policy", it can still be partial but never direct."""

VERIFY_PROMPT_BATCH = """You are a document relevance classifier. Given a user query and multiple documents, classify EACH document's relevance to the query.

Respond with ONLY a valid JSON array (no markdown fences). One object per document, in the same order:
[
  {"document_id": "POL-XXX-NNN", "relevance": "direct|partial|irrelevant", "evidence": "verbatim passage or empty string"}
]

Rules:
- "direct": The document directly answers or addresses the user's query.
- "partial": The document contains related information but doesn't fully answer the query.
- "irrelevant": The document has no meaningful connection to the query.
- Extract evidence verbatim from the document. Do not infer or hallucinate information.
- If the document is marked as DRAFT or "Not policy", it can still be partial but never direct."""
