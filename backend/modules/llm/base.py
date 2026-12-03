from abc import ABC, abstractmethod


class LLMProvider(ABC):

    @abstractmethod
    def chat(self, messages: list[dict], system: str | None = None, tools: list[dict] | None = None) -> dict:
        """Send messages to the LLM and return a structured response.

        Returns:
            {
                "content": str,              # text response
                "tool_calls": list[dict],     # [{name, input}] if any
                "stop_reason": str,           # "end_turn" | "tool_use" | "stop"
                "usage": {"input": int, "output": int}
            }
        """
        ...

    @abstractmethod
    def get_model_name(self) -> str:
        ...
