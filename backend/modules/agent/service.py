from schemas import AgentResponse


class AgentService:
    def handle_message(self, customer_id: str, message: str) -> AgentResponse:
        # TODO: system prompt, retrieval, Claude tool-use loop
        return AgentResponse(
            response_type="answer",
            message=f"[stub] Received: '{message}' for customer {customer_id}",
            citations=[],
        )
