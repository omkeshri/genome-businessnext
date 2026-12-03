import json
import subprocess
import uuid
from .base import LLMProvider


class CLIProvider(LLMProvider):

    def __init__(self):
        self._model = "claude-cli"

    def chat(self, messages: list[dict], system: str | None = None, tools: list[dict] | None = None) -> dict:
        prompt = self._build_prompt(messages, system, tools)

        if tools:
            return self._chat_with_tools(prompt, tools, system)

        return self._chat_simple(prompt, system)

    def get_model_name(self) -> str:
        return self._model

    def _chat_simple(self, prompt: str, system: str | None = None) -> dict:
        result = self._run_cli(prompt, system_extra=system)
        return {
            "content": result["text"],
            "tool_calls": [],
            "stop_reason": "end_turn",
            "usage": result["usage"],
        }

    def _chat_with_tools(self, prompt: str, tools: list[dict], system: str | None = None) -> dict:
        tool_instruction = self._build_tool_instruction(tools)
        combined_system = (system + "\n\n" + tool_instruction) if system else tool_instruction
        full_prompt = prompt

        schema = {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["tool_call", "respond"],
                },
                "tool_name": {"type": "string"},
                "tool_input": {"type": "object"},
                "text": {"type": "string"},
            },
            "required": ["action"],
        }

        result = self._run_cli(full_prompt, system_extra=combined_system, json_schema=schema)

        try:
            parsed = json.loads(result["text"])
        except (json.JSONDecodeError, TypeError):
            return {
                "content": result["text"],
                "tool_calls": [],
                "stop_reason": "end_turn",
                "usage": result["usage"],
            }

        if parsed.get("action") == "tool_call" and parsed.get("tool_name"):
            tool_id = f"cli_{uuid.uuid4().hex[:8]}"
            return {
                "content": "",
                "tool_calls": [{
                    "name": parsed["tool_name"],
                    "id": tool_id,
                    "input": parsed.get("tool_input", {}),
                }],
                "stop_reason": "tool_use",
                "usage": result["usage"],
            }

        return {
            "content": parsed.get("text", result["text"]),
            "tool_calls": [],
            "stop_reason": "end_turn",
            "usage": result["usage"],
        }

    def _build_prompt(self, messages: list[dict], system: str | None, tools: list[dict] | None) -> str:
        parts = []

        for msg in messages:
            role = msg["role"].upper()
            content = msg.get("content", "")

            if isinstance(content, list):
                text_parts = []
                for block in content:
                    if isinstance(block, dict):
                        btype = block.get("type", "")
                        if btype == "text":
                            text_parts.append(block["text"])
                        elif btype == "tool_use":
                            text_parts.append(f"[Called {block['name']}({json.dumps(block['input'])})]")
                        elif btype == "tool_result":
                            text_parts.append(f"[Tool result: {block.get('content', '')}]")
                    else:
                        text_parts.append(str(block))
                content = "\n".join(text_parts)

            if msg["role"] == "tool":
                parts.append(f"TOOL RESULT (id={msg.get('tool_use_id', '')}): {content}")
            else:
                parts.append(f"{role}: {content}")

        return "\n\n".join(parts)

    def _build_tool_instruction(self, tools: list[dict]) -> str:
        lines = ["You have these tools available:"]
        for t in tools:
            name = t["name"]
            desc = t.get("description", "")
            schema = t.get("input_schema", {})
            props = schema.get("properties", {})
            required = schema.get("required", [])

            lines.append(f"\n### {name}")
            lines.append(f"  Description: {desc}")
            lines.append("  Parameters:")
            for k, v in props.items():
                ptype = v.get("type", "any")
                req = " (REQUIRED)" if k in required else ""
                pdesc = v.get("description", "")
                enum = v.get("enum")
                if enum:
                    lines.append(f"    - {k}: {ptype}{req} — MUST be exactly one of: {json.dumps(enum)}")
                else:
                    lines.append(f"    - {k}: {ptype}{req}")
                if pdesc:
                    lines.append(f"      {pdesc}")

        lines.append("")
        lines.append("IMPORTANT: Respond with JSON. If you need to call a tool, use:")
        lines.append('  {"action": "tool_call", "tool_name": "<name>", "tool_input": {...}}')
        lines.append("When you're ready to respond to the customer, call respond_to_customer:")
        lines.append('  {"action": "tool_call", "tool_name": "respond_to_customer", "tool_input": {...}}')
        lines.append("Never respond with plain text. Always use a tool call.")
        lines.append("When a parameter has an enum constraint, you MUST use one of the listed values exactly. Do not invent new values.")

        return "\n".join(lines)

    def _run_cli(self, prompt: str, system_extra: str | None = None, json_schema: dict | None = None) -> dict:
        cmd = ["claude", "-p", "--output-format", "json"]

        if system_extra:
            cmd.extend(["--append-system-prompt", system_extra])

        if json_schema:
            cmd.extend(["--json-schema", json.dumps(json_schema)])

        try:
            proc = subprocess.run(
                cmd,
                input=prompt,
                capture_output=True,
                text=True,
                timeout=120,
            )

            if proc.returncode != 0:
                error_text = proc.stderr or proc.stdout or "CLI call failed"
                return {"text": f"Error: {error_text}", "usage": {"input": 0, "output": 0}}

            data = json.loads(proc.stdout)
            return {
                "text": data.get("result", ""),
                "usage": {
                    "input": data.get("usage", {}).get("input_tokens", 0),
                    "output": data.get("usage", {}).get("output_tokens", 0),
                },
            }

        except subprocess.TimeoutExpired:
            return {"text": "Error: CLI call timed out", "usage": {"input": 0, "output": 0}}
        except (json.JSONDecodeError, Exception) as e:
            return {"text": f"Error: {e}", "usage": {"input": 0, "output": 0}}
