import json
import os
from openai import OpenAI
from .base import LLMProvider


class OpenAIProvider(LLMProvider):

    def __init__(self, api_key: str | None = None, model: str | None = None, base_url: str | None = None):
        self._api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self._model = model or os.getenv("LLM_MODEL", "gpt-4o")
        self._base_url = base_url or os.getenv("OPENAI_BASE_URL")
        self._max_tokens = int(os.getenv("LLM_MAX_TOKENS", "4096"))
        client_kwargs: dict = {"api_key": self._api_key}
        if self._base_url:
            client_kwargs["base_url"] = self._base_url
        self._client = OpenAI(**client_kwargs)

    def chat(self, messages: list[dict], system: str | None = None, tools: list[dict] | None = None) -> dict:
        oai_messages = []
        if system:
            oai_messages.append({"role": "system", "content": system})
        for msg in messages:
            oai_messages.append(self._convert_message(msg))

        kwargs: dict = {
            "model": self._model,
            "messages": oai_messages,
            "max_tokens": self._max_tokens,
        }
        if tools:
            kwargs["tools"] = [self._convert_tool(t) for t in tools]

        response = self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]

        content_text = choice.message.content or ""
        tool_calls = []
        if choice.message.tool_calls:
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

        content = msg.get("content", "")

        if msg.get("role") == "assistant" and isinstance(content, list):
            text_parts = []
            tool_calls = []
            for block in content:
                if not isinstance(block, dict):
                    text_parts.append(str(block))
                elif block.get("type") == "text":
                    text_parts.append(block["text"])
                elif block.get("type") == "tool_use":
                    tool_calls.append({
                        "id": block["id"],
                        "type": "function",
                        "function": {
                            "name": block["name"],
                            "arguments": json.dumps(block["input"]),
                        },
                    })
            result: dict = {
                "role": "assistant",
                "content": "\n".join(text_parts) if text_parts else None,
            }
            if tool_calls:
                result["tool_calls"] = tool_calls
            return result

        if isinstance(content, list):
            content = "\n".join(
                b["text"] if isinstance(b, dict) and b.get("type") == "text" else str(b)
                for b in content
            )

        return {"role": msg["role"], "content": content}

    def _convert_tool(self, tool: dict) -> dict:
        return {
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool.get("description", ""),
                "parameters": tool.get("input_schema", {}),
            },
        }
