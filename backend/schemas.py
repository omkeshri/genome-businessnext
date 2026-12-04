from pydantic import BaseModel


class ChatRequest(BaseModel):
    customer_id: str
    message: str


class Citation(BaseModel):
    document_id: str
    section: str
    quote: str


class ServiceRequest(BaseModel):
    sr_id: str
    category: str
    sla_hours: int
    summary: str


class AgentResponse(BaseModel):
    response_type: str  # answer | decline_with_reason | raise_request | refuse
    message: str
    citations: list[Citation] = []
    service_request: ServiceRequest | None = None
    decline_reason_code: str | None = None
    routing_suggested: str | None = None
    trace_id: str | None = None


class CustomerSummary(BaseModel):
    customer_id: str
    name: str
    card_product: str
