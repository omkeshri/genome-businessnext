from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from modules.agent.router import router as agent_router
from modules.customers.router import router as customers_router

load_dotenv()

app = FastAPI(title="GENOME Service Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "https://genome-businessnext-saeh.vercel.app"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent_router)
app.include_router(customers_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
