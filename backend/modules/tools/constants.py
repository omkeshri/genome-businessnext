from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data"
CORPUS_DIR = DATA_DIR / "policy_corpus"

QUEUE_SLA = {
    "CARDS_URGENT": 4,
    "DISPUTES": 48,
    "SELFSERVE": 24,
    "CREDIT_OPS": 72,
    "PAYMENTS": 48,
    "COMPLAINTS": 120,
    "GENERAL": 24,
}
