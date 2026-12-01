from fastapi import APIRouter

from schemas import AgentResponse, ChatRequest

from .service import AgentService

router = APIRouter(prefix="/api", tags=["agent"])
agent_service = AgentService()


@router.post("/chat", response_model=AgentResponse)
def chat(req: ChatRequest):
    return agent_service.handle_message(req.customer_id, req.message)
