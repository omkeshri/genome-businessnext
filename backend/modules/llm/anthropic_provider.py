import os
import anthropic
from .base import LLMProvider


class AnthropicProvider(LLMProvider):

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self._api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self._model = model or os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
        self._client = anthropic.Anthropic(api_key=self._api_key)

    def chat(self, messages: list[dict], system: str | None = None, tools: list[dict] | None = None) -> dict:
        kwargs: dict = {
            "model": self._model,
            "max_tokens": 4096,
            "messages": messages,
        }
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = tools

        response = self._client.messages.create(**kwargs)

        content_text = ""
        tool_calls = []
        for block in response.content:
            if block.type == "text":
                content_text += block.text
            elif block.type == "tool_use":
                tool_calls.append({"name": block.name, "id": block.id, "input": block.input})

        return {
            "content": content_text,
            "tool_calls": tool_calls,
            "stop_reason": response.stop_reason,
            "usage": {
                "input": response.usage.input_tokens,
                "output": response.usage.output_tokens,
            },
        }

    def get_model_name(self) -> str:
        return self._model
