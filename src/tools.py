
import re
import pandas as pd
import joblib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def get_order_details(order_id):
    """Return the requested order's customer-care details."""
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):
        return {"error": "Invalid order ID. Expected ORD followed by six digits."}

    path = ROOT / "data/processed/orders_clean.csv"
    orders = pd.read_csv(path)
    match = orders[orders["order_id"].astype(str) == order_id]

    if match.empty:
        return {"error": f"Order {order_id} was not found."}

    row = match.iloc[0]
    promised = float(row["promised_eta_min"])
    actual = float(row["actual_delivery_min"])

    return {
        "order_id": order_id,
        "city": row["city"],
        "payment_mode": row["payment_mode"],
        "promised_delivery_min": promised,
        "actual_delivery_min": actual,
        "delay_min": actual - promised,
        "order_value_inr": float(row["order_value_inr"]),
        "membership_level": row["membership_level"]
    }


def check_delay_compensation(order_id):
    """Apply policy P01 to calculate delay compensation in INR."""
    details = get_order_details(order_id)
    if "error" in details:
        return details

    delay = details["delay_min"]

    if delay >= 60:
        amount = 100
    elif delay >= 30:
        amount = 50
    else:
        amount = 0

    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": amount,
        "policy_id": "P01"
    }


def predict_refund_risk(order_id):
    """Engineer one cleaned order and predict its refund risk."""
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):
        return {"error": "Invalid order ID."}

    import sys
    sys.path.insert(0, str(ROOT / "src"))
    import features
    import predict

    path = ROOT / "data/processed/orders_clean.csv"
    orders = pd.read_csv(path)
    match = orders[orders["order_id"].astype(str) == order_id]

    if match.empty:
        return {"error": f"Order {order_id} was not found."}

    order = match.copy()
    order["order_date"] = pd.to_datetime(order["order_date"])
    engineered = features.build_features(order)

    bundle = predict.load_model(str(ROOT / "models/model_v2.pkl"))
    result = predict.predict_one(order.iloc[0].to_dict())

    return {
        "order_id": order_id,
        "refund_risk_probability": float(result["refund_risk_probability"]),
        "risk_threshold": float(bundle["risk_threshold"]),
        "high_refund_risk": bool(
            result["refund_risk_probability"] >= bundle["risk_threshold"]
        ),
        "risk_label": result.get("risk_label")
    }


def search_policy(query):
    """Retrieve the three most relevant policy chunks."""
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    import rag

    results = rag.retrieve(query, k=3)
    return results[:3]
