import json
from .schemas import RetrievalResult
from modules.llm.factory import get_llm_provider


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


def _extract_json_array(text: str) -> str:
    """Extract a JSON array from text that may have surrounding prose, markdown fences, or trailing content."""
    # Strip markdown fences if present anywhere
    if "```" in text:
        parts = text.split("```")
        for part in parts:
            stripped = part.strip()
            if stripped.startswith("json"):
                stripped = stripped[4:].strip()
            if stripped.startswith("["):
                text = stripped
                break
    # Find the first [ and match its closing ]
    start = text.find("[")
    if start == -1:
        return text
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        c = text[i]
        if escape:
            escape = False
            continue
        if c == "\\":
            escape = True
            continue
        if c == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    return text[start:]


def _extract_json_object(text: str) -> str:
    """Extract a JSON object from text that may have surrounding prose or markdown fences."""
    if "```" in text:
        parts = text.split("```")
        for part in parts:
            stripped = part.strip()
            if stripped.startswith("json"):
                stripped = stripped[4:].strip()
            if stripped.startswith("{"):
                text = stripped
                break
    start = text.find("{")
    if start == -1:
        return text
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        c = text[i]
        if escape:
            escape = False
            continue
        if c == "\\":
            escape = True
            continue
        if c == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    return text[start:]


def verify_relevance(query: str, candidates: list[RetrievalResult]) -> list[RetrievalResult]:
    provider = get_llm_provider()

    if provider.get_model_name() == "claude-cli":
        return _verify_batch(query, candidates, provider)
    return _verify_individual(query, candidates, provider)


def _verify_batch(query: str, candidates: list[RetrievalResult], provider) -> list[RetrievalResult]:
    """Single LLM call for all candidates — used by CLI provider to avoid per-doc subprocess overhead."""
    doc_parts = []
    for i, c in enumerate(candidates):
        doc_parts.append(f"--- Document {i+1} ---\nID: {c.document_id}\nTitle: {c.title}\nContent:\n{c.content}")

    message = f'User query: "{query}"\n\n' + "\n\n".join(doc_parts)

    try:
        response = provider.chat(
            messages=[{"role": "user", "content": message}],
            system=VERIFY_PROMPT_BATCH,
        )
        text = response["content"].strip()
        json_text = _extract_json_array(text)
        results = json.loads(json_text)

        result_map = {r["document_id"]: r for r in results}
        for c in candidates:
            r = result_map.get(c.document_id, {})
            c.relevance = r.get("relevance", "unverified")
            c.evidence = r.get("evidence", "")
    except (json.JSONDecodeError, KeyError, TypeError):
        for c in candidates:
            c.relevance = "unverified"
            c.evidence = ""

    return candidates


def _verify_individual(query: str, candidates: list[RetrievalResult], provider) -> list[RetrievalResult]:
    """One LLM call per candidate — used by SDK providers (Anthropic/OpenAI)."""
    verified = []

    for candidate in candidates:
        message = f"""User query: "{query}"

Document ID: {candidate.document_id}
Document Title: {candidate.title}
Document Content:
{candidate.content}"""

        try:
            response = provider.chat(
                messages=[{"role": "user", "content": message}],
                system=VERIFY_PROMPT,
            )
            text = _extract_json_object(response["content"].strip())
            result = json.loads(text)
            candidate.relevance = result.get("relevance", "irrelevant")
            candidate.evidence = result.get("evidence", "")
        except (json.JSONDecodeError, KeyError):
            candidate.relevance = "unverified"
            candidate.evidence = ""

        verified.append(candidate)

    return verified
