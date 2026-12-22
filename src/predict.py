
import joblib
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "model_v2.pkl"


def load_model(version="v2"):
    """Load v1 or v2 as a prediction-compatible model bundle."""
    model_files = {
        "v1": ROOT / "models" / "model_v1.pkl",
        "v2": ROOT / "models" / "model_v2.pkl",
        "model_v1": ROOT / "models" / "model_v1.pkl",
        "model_v2": ROOT / "models" / "model_v2.pkl",
    }

    if version not in model_files:
        raise ValueError("version must be 'v1' or 'v2'")

    loaded = joblib.load(model_files[version])

    if isinstance(loaded, dict):
        return loaded

    metadata = joblib.load(ROOT / "models" / "model_v2.pkl")
    return {
        "model": loaded,
        "model_name": "Logistic Regression v1",
        "feature_columns": metadata["feature_columns"],
        "risk_threshold": 0.5,
    }


def _prepare_raw_orders(orders, bundle):
    """Convert cleaned orders into the exact model feature structure."""
    from src.features import build_features

    if isinstance(orders, dict):
        orders = pd.DataFrame([orders])
    else:
        orders = orders.copy()

    if not isinstance(orders, pd.DataFrame):
        orders = pd.DataFrame(orders)

    orders = orders.copy()

    if "order_date" in orders.columns:
        orders["order_date"] = pd.to_datetime(orders["order_date"])

    # Reuse the project's existing feature engineering.
    engineered = build_features(orders)

    # Attach customer segments.
    segment_path = ROOT / "data" / "processed" / "customer_segments.csv"
    segments = pd.read_csv(segment_path)

    segment_columns = ["customer_id", "segment", "segment_name"]
    engineered = engineered.merge(
        segments[segment_columns],
        on="customer_id",
        how="left"
    )

    # Create the remaining categorical dummy columns.
    categorical = [
        col for col in [
            "city",
            "membership_level",
            "distance_band",
            "segment_name"
        ]
        if col in engineered.columns
    ]

    engineered = pd.get_dummies(
        engineered,
        columns=categorical,
        dtype=int
    )

    # Ensure all trained features exist and have the training order.
    feature_columns = bundle["feature_columns"]
    engineered = engineered.reindex(
        columns=feature_columns,
        fill_value=0
    )

    return engineered


def _predict_features(orders, model_bundle):
    """Predict from already-engineered features."""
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


def predict_one(order, model_bundle=None):
    """
    Predict one order.

    Supports:
    1. predict_one(cleaned_order_dict)
    2. predict_one(engineered_order, loaded_model_bundle)
    """
    if model_bundle is not None:
        result = _predict_features(order, model_bundle)
    else:
        model_bundle = load_model()
        features = _prepare_raw_orders(order, model_bundle)
        result = _predict_features(features, model_bundle)

    return result.iloc[0].to_dict()


def predict_batch(input_csv, output_csv=None):
    """
    Predict a batch from a cleaned-order CSV.
    Writes results to output_csv when provided.
    Returns a DataFrame.
    """
    bundle = load_model()

    if isinstance(input_csv, pd.DataFrame):
        orders = input_csv.copy()
    else:
        orders = pd.read_csv(input_csv)

    features = _prepare_raw_orders(orders, bundle)
    predictions = _predict_features(features, bundle)

    results = orders.copy()
    results["refund_risk_probability"] = (
        predictions["refund_risk_probability"].values
    )
    results["refund_risk_prediction"] = (
        predictions["refund_risk_prediction"].values
    )
    results["risk_label"] = predictions["risk_label"].values

    if output_csv is not None:
        Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
        results.to_csv(output_csv, index=False)

    return results
