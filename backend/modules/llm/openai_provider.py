import os
from openai import OpenAI
from .base import LLMProvider


class OpenAIProvider(LLMProvider):

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self._api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self._model = model or os.getenv("LLM_MODEL", "gpt-4o")
        self._client = OpenAI(api_key=self._api_key)

    def chat(self, messages: list[dict], system: str | None = None, tools: list[dict] | None = None) -> dict:
        oai_messages = []
        if system:
            oai_messages.append({"role": "system", "content": system})
        for msg in messages:
            oai_messages.append(self._convert_message(msg))

        kwargs: dict = {
            "model": self._model,
            "messages": oai_messages,
        }
        if tools:
            kwargs["tools"] = [self._convert_tool(t) for t in tools]

        response = self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]

        content_text = choice.message.content or ""
        tool_calls = []
        if choice.message.tool_calls:
            import json
            for tc in choice.message.tool_calls:
                tool_calls.append({
                    "name": tc.function.name,
                    "id": tc.id,
                    "input": json.loads(tc.function.arguments),
                })

        return {
            "content": content_text,
            "tool_calls": tool_calls,
            "stop_reason": "tool_use" if tool_calls else "end_turn",
            "usage": {
                "input": response.usage.prompt_tokens if response.usage else 0,
                "output": response.usage.completion_tokens if response.usage else 0,
            },
        }

    def get_model_name(self) -> str:
        return self._model

    def _convert_message(self, msg: dict) -> dict:
        if msg.get("role") == "tool":
            return {
                "role": "tool",
                "tool_call_id": msg.get("tool_use_id", ""),
                "content": msg.get("content", ""),
            }
        return {"role": msg["role"], "content": msg.get("content", "")}

    def _convert_tool(self, tool: dict) -> dict:
        return {
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool.get("description", ""),
                "parameters": tool.get("input_schema", {}),
            },
        }
