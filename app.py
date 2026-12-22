import sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from predict import predict_one, load_model
from text import classify_ticket
from agent import run_agent
from memory import Memory

app = FastAPI(title="Swiggy Care Copilot API", version="1.0.0")
sessions = {}

class OrderRequest(BaseModel):
    customer_id: str
    order_date: str
    order_hour: int
    city: str
    city_tier: str
    cuisine_category: str
    membership_level: str
    payment_mode: str
    weather: str
    items_count: int
    order_value_inr: float
    delivery_distance_km: float
    promised_eta_min: float
    actual_delivery_min: float
    restaurant_rating: float
    customer_age: float
    customer_tenure_days: int
    orders_last_90d: int
    avg_order_value_inr: float
    is_high_value_order: bool
    order_id: Optional[str] = None

class TicketRequest(BaseModel):
    ticket_text: str = Field(min_length=1)

class AskRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str = Field(min_length=1)

@app.get("/health")
def health():
    bundle = load_model()
    return {
        "status": "healthy",
        "model_version": "model_v2",
        "model_name": bundle["model_name"]
    }

@app.post("/predict-risk")
def predict_risk(request: OrderRequest):
    try:
        result = predict_one(request.model_dump())
        bundle = load_model()
        probability = float(result["refund_risk_probability"])
        threshold = float(bundle["risk_threshold"])

        return {
            "order_id": request.order_id,
            "customer_id": request.customer_id,
            "refund_risk_probability": probability,
            "threshold": threshold,
            "high_refund_risk": probability >= threshold,
            "risk_label": result["risk_label"]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/triage")
def triage(request: TicketRequest):
    try:
        category, confidence = classify_ticket(request.ticket_text)
        return {"category": category, "confidence": float(confidence)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/ask")
def ask(request: AskRequest):
    try:
        if request.session_id not in sessions:
            sessions[request.session_id] = Memory()

        result = run_agent(request.message, sessions[request.session_id])

        return {
            "session_id": request.session_id,
            "answer": result["answer"],
            "trace": result["trace"]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
