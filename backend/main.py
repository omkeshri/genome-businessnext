import json
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from modules.agent.router import router as agent_router
from schemas import CustomerSummary

load_dotenv()

app = FastAPI(title="GENOME Service Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent_router)

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/customers", response_model=list[CustomerSummary])
def get_customers():
    accounts = json.loads((DATA_DIR / "accounts.json").read_text())
    return [
        CustomerSummary(
            customer_id=a["customer_id"],
            name=a["name"],
            card_product=a["card_product"],
        )
        for a in accounts.values()
    ]
