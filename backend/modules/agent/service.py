import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from schemas import AgentResponse, Citation, ServiceRequest
from modules.llm.factory import get_llm_provider
from modules.retrieval.service import RetrievalService
from modules.tools.service import ToolService
from modules.agent.prompt import SYSTEM_PROMPT, SYSTEM_PROMPT_VERSION
from modules.agent.constants import MAX_TOOL_LOOPS, TRACES_PATH, TOOL_DEFINITIONS


retrieval_service = RetrievalService()
tool_service = ToolService()


class AgentService:

    def handle_message(self, customer_id: str, message: str) -> AgentResponse:
        try:
            return self._run_agent_loop(customer_id, message)
        except Exception as exc:
            trace_id = f"tr-{datetime.now(timezone.utc):%Y%m%d}-{uuid4().hex[:6]}"
            trace = {
                "trace_id": trace_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "customer_id": customer_id,
                "query": message,
                "model": "unknown",
                "system_prompt_version": SYSTEM_PROMPT_VERSION,
                "retrieval": {"status": "error", "docs_returned": 0, "doc_ids": []},
                "llm_calls": [],
                "total_input_tokens": 0,
                "total_output_tokens": 0,
                "estimated_cost_usd": 0,
                "tool_calls": [],
                "response_type": "refuse",
                "latency_ms": 0,
                "errors": [str(exc)],
            }
            self._write_trace(trace)
            return AgentResponse(
                response_type="refuse",
                message="I'm sorry, I'm experiencing technical difficulties right now. Please try again shortly.",
                trace_id=trace_id,
            )

    def _run_agent_loop(self, customer_id: str, message: str) -> AgentResponse:
        trace_id = f"tr-{datetime.now(timezone.utc):%Y%m%d}-{uuid4().hex[:6]}"
        start_time = time.time()
        llm_calls: list[dict] = []
        total_input_tokens = 0
        total_output_tokens = 0
        tool_names: list[str] = []
        errors: list[str] = []

        retrieval_response = retrieval_service.search(message)

        policy_context = self._build_policy_context(retrieval_response)
        system = SYSTEM_PROMPT + "\n\n## Retrieved policy documents\n" + policy_context

        messages = [{"role": "user", "content": f"[Customer: {customer_id}]\n\n{message}"}]

        provider = get_llm_provider()
        retry_tracker: dict[str, int] = {}
        final_response = None

        for loop_i in range(MAX_TOOL_LOOPS):
            response = provider.chat(messages=messages, system=system, tools=TOOL_DEFINITIONS)

            usage = response.get("usage", {})
            inp_tok = usage.get("input", 0)
            out_tok = usage.get("output", 0)
            total_input_tokens += inp_tok
            total_output_tokens += out_tok

            if not response["tool_calls"]:
                llm_calls.append({"loop": loop_i + 1, "input_tokens": inp_tok, "output_tokens": out_tok, "tool_called": None})
                final_response = AgentResponse(
                    response_type="answer",
                    message=response["content"] or "I wasn't able to formulate a response. Please try rephrasing your question.",
                    trace_id=trace_id,
                )
                break

            tool_results = []
            loop_tool = None

            for tool_call in response["tool_calls"]:
                name = tool_call["name"]
                tool_input = tool_call["input"]
                tool_id = tool_call["id"]
                tool_names.append(name)
                loop_tool = name

                if name == "respond_to_customer":
                    final_response = self._parse_respond_to_customer(tool_input)
                    final_response.trace_id = trace_id
                    break

                result = self._execute_tool(name, tool_input, customer_id, retry_tracker)
                if isinstance(result, dict) and result.get("error"):
                    errors.append(f"{name}: {result['error']}")
                tool_results.append({"role": "tool", "tool_use_id": tool_id, "content": str(result)})

            llm_calls.append({"loop": loop_i + 1, "input_tokens": inp_tok, "output_tokens": out_tok, "tool_called": loop_tool})

            if final_response:
                break

            assistant_content = []
            if response["content"]:
                assistant_content.append({"type": "text", "text": response["content"]})
            for tc in response["tool_calls"]:
                assistant_content.append({"type": "tool_use", "id": tc["id"], "name": tc["name"], "input": tc["input"]})

            messages.append({"role": "assistant", "content": assistant_content})
            messages.extend(tool_results)

        if not final_response:
            final_response = AgentResponse(
                response_type="refuse",
                message="I'm sorry, I wasn't able to resolve your query. Please contact customer support directly.",
                trace_id=trace_id,
            )

        latency_ms = round((time.time() - start_time) * 1000)
        estimated_cost = (total_input_tokens / 1_000_000) * 3.0 + (total_output_tokens / 1_000_000) * 15.0

        retrieval_doc_ids = [doc.document_id for doc in retrieval_response.results]
        trace = {
            "trace_id": trace_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "customer_id": customer_id,
            "query": message,
            "model": provider.get_model_name(),
            "system_prompt_version": SYSTEM_PROMPT_VERSION,
            "retrieval": {
                "status": retrieval_response.status,
                "docs_returned": len(retrieval_response.results),
                "doc_ids": retrieval_doc_ids,
            },
            "llm_calls": llm_calls,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "estimated_cost_usd": round(estimated_cost, 6),
            "tool_calls": tool_names,
            "response_type": final_response.response_type,
            "latency_ms": latency_ms,
            "errors": errors,
        }

        self._write_trace(trace)
        return final_response

    def _build_policy_context(self, retrieval_response) -> str:
        if not retrieval_response.results:
            return "No relevant policy documents were found for this query."

        parts = []
        for doc in retrieval_response.results:
            parts.append(f"### {doc.document_id}: {doc.title}\n{doc.content}")
        return "\n\n---\n\n".join(parts)

    def _execute_tool(self, name: str, tool_input: dict, customer_id: str, retry_tracker: dict) -> dict:
        if name == "get_account_state":
            cid = tool_input.get("customer_id", customer_id)
            result = tool_service.get_account_state(cid)

            if result.get("error") == "UpstreamTimeout":
                retry_key = f"get_account_state:{cid}"
                if retry_tracker.get(retry_key, 0) < 1:
                    retry_tracker[retry_key] = retry_tracker.get(retry_key, 0) + 1
                    result = tool_service.get_account_state(cid)

            return result

        if name == "get_policy_document":
            return tool_service.get_policy_document(
                document_id=tool_input.get("document_id", ""),
            )

        if name == "raise_service_request":
            return tool_service.raise_service_request(
                customer_id=tool_input.get("customer_id", customer_id),
                category=tool_input.get("category", "GENERAL"),
                summary=tool_input.get("summary", ""),
            )

        return {"error": "UnknownTool", "tool": name}

    def _write_trace(self, trace: dict) -> None:
        try:
            os.makedirs(TRACES_PATH.parent, exist_ok=True)
            with open(TRACES_PATH, "a", encoding="utf-8") as f:
                f.write(json.dumps(trace, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def _parse_respond_to_customer(self, tool_input: dict) -> AgentResponse:
        citations = []
        for c in tool_input.get("citations", []):
            citations.append(Citation(
                document_id=c.get("document_id", ""),
                section=c.get("section", ""),
                quote=c.get("quote", ""),
            ))

        service_request = None
        sr_data = tool_input.get("service_request")
        if sr_data:
            service_request = ServiceRequest(
                sr_id=sr_data.get("sr_id", ""),
                category=sr_data.get("category", ""),
                sla_hours=sr_data.get("sla_hours", 0),
                summary=sr_data.get("summary", ""),
            )

        return AgentResponse(
            response_type=tool_input.get("response_type", "answer"),
            message=tool_input.get("message", ""),
            citations=citations,
            service_request=service_request,
            decline_reason_code=tool_input.get("decline_reason_code"),
            routing_suggested=tool_input.get("routing_suggested"),
        )
