import json
import random
import time
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "data"

QUEUE_SLA = {
    "CARDS_URGENT": 4,
    "DISPUTES": 48,
    "SELFSERVE": 24,
    "CREDIT_OPS": 72,
    "PAYMENTS": 48,
    "COMPLAINTS": 120,
    "GENERAL": 24,
}


CORPUS_DIR = DATA_DIR / "policy_corpus"


class ToolService:

    def __init__(self):
        self._accounts: dict = json.loads((DATA_DIR / "accounts.json").read_text())
        self._sr_counter = 0
        self._policy_docs: dict[str, dict] = self._load_policy_docs()

    def _load_policy_docs(self) -> dict[str, dict]:
        docs = {}
        if not CORPUS_DIR.exists():
            return docs
        for path in CORPUS_DIR.glob("*.md"):
            doc_id = path.stem.split("_")[0]
            text = path.read_text()
            lines = text.strip().split("\n")
            title = lines[0].lstrip("# ") if lines else doc_id
            docs[doc_id] = {"document_id": doc_id, "title": title, "content": text}
        return docs

    def get_account_state(self, customer_id: str) -> dict:
        time.sleep(0.4)

        if random.randint(1, 12) == 1:
            return {"error": "UpstreamTimeout", "message": "Account service did not respond within 5s."}

        if customer_id not in self._accounts:
            return {"error": "CustomerNotFound", "customer_id": customer_id}

        return self._accounts[customer_id]

    def get_policy_document(self, document_id: str) -> dict:
        doc_id = document_id.upper().strip()
        if doc_id in self._policy_docs:
            return self._policy_docs[doc_id]
        return {"error": "DocumentNotFound", "document_id": document_id}

    def raise_service_request(self, customer_id: str, category: str, summary: str) -> dict:
        category_upper = category.upper()

        if category_upper not in QUEUE_SLA:
            return {
                "error": "InvalidCategory",
                "message": f"Unknown category '{category}'. Valid: {', '.join(QUEUE_SLA.keys())}",
            }

        if customer_id not in self._accounts:
            return {"error": "CustomerNotFound", "customer_id": customer_id}

        self._sr_counter += 1
        sr_id = f"SR-{int(time.time())}-{self._sr_counter:04d}"
        sla_hours = QUEUE_SLA[category_upper]

        return {
            "sr_id": sr_id,
            "customer_id": customer_id,
            "category": category_upper,
            "sla_hours": sla_hours,
            "summary": summary,
        }
