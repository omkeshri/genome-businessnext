import json

from schemas import CustomerSummary
from .constants import DATA_DIR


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
