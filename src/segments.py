from pathlib import Path
import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

CUSTOMER_COLUMNS = [
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days",
]


def build_customer_table(orders):
    return (
        orders.groupby("customer_id", as_index=False)
        .agg({
            "orders_last_90d": "first",
            "avg_order_value_inr": "first",
            "customer_tenure_days": "first",
        })
    )


def evaluate_kmeans(customer_table):
    scaler = StandardScaler()
    X = scaler.fit_transform(customer_table[CUSTOMER_COLUMNS])

    results = []
    for k in range(2, 7):
        model = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = model.fit_predict(X)
        results.append({
            "k": k,
            "inertia": model.inertia_,
            "silhouette": silhouette_score(X, labels),
        })

    return pd.DataFrame(results)


def fit_segments(orders, output_dir="data/processed",
                 model_path="models/segmenter.pkl"):
    customer_table = build_customer_table(orders)

    scaler = StandardScaler()
    X = scaler.fit_transform(customer_table[CUSTOMER_COLUMNS])

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    customer_table["segment"] = kmeans.fit_predict(X)

    names = {
        0: "New / Occasional Customers",
        1: "Loyal / Frequent Customers",
        2: "High-Value Customers",
    }
    customer_table["segment_name"] = customer_table["segment"].map(names)

    mapping = customer_table[
        ["customer_id", "segment", "segment_name"]
    ].copy()

    joined = orders.drop(
        columns=["segment", "segment_name"], errors="ignore"
    ).merge(mapping, on="customer_id", how="left")

    profiles = joined.groupby(
        ["segment", "segment_name"], as_index=False
    ).agg(
        customers=("customer_id", "nunique"),
        orders=("order_id", "count"),
        orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "mean"),
        refund_rate=("refund_requested", "mean"),
    )

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    Path(model_path).parent.mkdir(parents=True, exist_ok=True)

    joined.to_csv(Path(output_dir) / "orders_model.csv", index=False)
    mapping[["customer_id", "segment", "segment_name"]].to_csv(
        Path(output_dir) / "customer_segments.csv", index=False
    )
    joblib.dump({"scaler": scaler, "kmeans": kmeans}, model_path)

    return joined, mapping, profiles
