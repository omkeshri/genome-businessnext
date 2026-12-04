import os
import anthropic
from .base import LLMProvider


class AnthropicProvider(LLMProvider):

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self._api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self._model = model or os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
        self._client = anthropic.Anthropic(api_key=self._api_key)

    def chat(self, messages: list[dict], system: str | None = None, tools: list[dict] | None = None) -> dict:
        converted = self._convert_messages(messages)
        kwargs: dict = {
            "model": self._model,
            "max_tokens": 4096,
            "messages": converted,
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

    def _convert_messages(self, messages: list[dict]) -> list[dict]:
        converted = []
        for msg in messages:
            if msg.get("role") == "tool":
                tool_result = {
                    "type": "tool_result",
                    "tool_use_id": msg.get("tool_use_id", ""),
                    "content": msg.get("content", ""),
                }
                if converted and converted[-1]["role"] == "user":
                    converted[-1]["content"].append(tool_result)
                else:
                    converted.append({"role": "user", "content": [tool_result]})
            elif msg.get("role") == "assistant" and isinstance(msg.get("content"), list):
                converted.append(msg)
            else:
                converted.append(msg)
        return converted
