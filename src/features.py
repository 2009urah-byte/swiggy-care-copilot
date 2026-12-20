import pandas as pd

def build_features(df):
    features = df.copy()

    features["order_month"] = features["order_date"].dt.month
    features["order_dayofweek"] = features["order_date"].dt.dayofweek
    features["is_weekend"] = (
        features["order_dayofweek"] >= 5
    ).astype(int)

    features["delay_min"] = (
        features["actual_delivery_min"] -
        features["promised_eta_min"]
    )

    # As defined in the project brief
    features["delay_ratio"] = (
        features["delay_min"] /
        features["promised_eta_min"]
    )

    features["value_per_item"] = (
        features["order_value_inr"] /
        features["items_count"]
    )

    features["distance_band"] = pd.cut(
        features["delivery_distance_km"],
        bins=[-float("inf"), 2, 5, 8, float("inf")],
        labels=["near", "medium", "far", "very_far"],
        include_lowest=True
    )

    membership_mapping = {
        "Basic": 0,
        "Silver": 1,
        "Gold": 2
    }

    features["membership_level_code"] = (
        features["membership_level"].map(membership_mapping)
    )

    categorical_columns = [
        "city_tier",
        "cuisine_category",
        "payment_mode",
        "weather"
    ]

    features = pd.get_dummies(
        features,
        columns=categorical_columns,
        dtype=int
    )

    return features
