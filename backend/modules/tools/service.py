import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "data"


class ToolService:
    def __init__(self):
        self._accounts: dict = json.loads((DATA_DIR / "accounts.json").read_text())

    def get_account_state(self, customer_id: str) -> dict:
        # TODO: 400ms latency, 1/12 random UpstreamTimeout, CustomerNotFound
        if customer_id not in self._accounts:
            return {"error": "CustomerNotFound", "customer_id": customer_id}
        return self._accounts[customer_id]

    def raise_service_request(self, customer_id: str, category: str, summary: str) -> dict:
        # TODO: validate against 7 queues, return SR ID + SLA
        return {"sr_id": "SR-STUB-001", "category": category, "sla_hours": 24, "summary": summary}
