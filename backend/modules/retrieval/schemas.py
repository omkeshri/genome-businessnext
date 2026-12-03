from pydantic import BaseModel


class RetrievalResult(BaseModel):
    document_id: str
    title: str
    content: str
    score: float
    relevance: str = "unverified"
    evidence: str = ""


class RetrievalResponse(BaseModel):
    status: str
    results: list[RetrievalResult] = []
    reason: str = ""
