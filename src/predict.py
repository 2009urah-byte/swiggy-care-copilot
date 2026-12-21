
import joblib
import pandas as pd

MODEL_PATH = "models/model_v2.pkl"


def load_model(model_path=MODEL_PATH):
    """Load the champion model bundle."""
    return joblib.load(model_path)


def predict_batch(orders, model_bundle):
    """
    Predict refund risk for a batch of orders.

    orders must contain the same engineered features
    used during model training.
    """
    if isinstance(orders, dict):
        orders = pd.DataFrame([orders])
    elif not isinstance(orders, pd.DataFrame):
        orders = pd.DataFrame(orders)

    feature_columns = model_bundle["feature_columns"]
    model = model_bundle["model"]
    threshold = model_bundle["risk_threshold"]

    X = orders.reindex(columns=feature_columns, fill_value=0)

    probabilities = model.predict_proba(X)[:, 1]
    predictions = (probabilities >= threshold).astype(int)

    results = orders.copy()
    results["refund_risk_probability"] = probabilities
    results["refund_risk_prediction"] = predictions
    results["risk_label"] = [
        "High Risk" if p == 1 else "Low Risk"
        for p in predictions
    ]

    return results


def predict_one(order, model_bundle):
    """Predict refund risk for a single engineered order."""
    result = predict_batch(order, model_bundle)
    return result.iloc[0].to_dict()
