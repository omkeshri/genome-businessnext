import json
from pathlib import Path

from schemas import CustomerSummary

DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "data"


class CustomerService:
    def get_all(self) -> list[CustomerSummary]:
        accounts = json.loads((DATA_DIR / "accounts.json").read_text())
        return [
            CustomerSummary(
                customer_id=a["customer_id"],
                name=a["name"],
                card_product=a["card_product"],
            )
            for a in accounts.values()
        ]
