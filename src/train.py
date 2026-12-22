import pandas as pd

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix
)


def prepare_data():
    from src.data import read_orders, clean_orders
    from src.predict import load_model, _prepare_raw_orders

    orders = clean_orders(read_orders())
    bundle = load_model()
    X = _prepare_raw_orders(orders, bundle)
    y = orders["refund_requested"].astype(int)
    return X, y


def split_data(X, y):
    return train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )


def build_logistic_model():
    return Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])


def evaluate_model(model, X_test, y_test):
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)

    return {
        "confusion_matrix": confusion_matrix(y_test, predictions),
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "f1": f1_score(y_test, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y_test, probabilities),
    }


def train_and_evaluate():
    X, y = prepare_data()
    X_train, X_test, y_train, y_test = split_data(X, y)

    model = build_logistic_model()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(
        model, X_train, y_train, cv=cv, scoring="roc_auc"
    )

    model.fit(X_train, y_train)
    metrics = evaluate_model(model, X_test, y_test)

    print("Training rows:", len(X_train))
    print("Test rows:", len(X_test))
    print("Training refund cases:", int(y_train.sum()))
    print("Test refund cases:", int(y_test.sum()))
    print("5-fold CV ROC-AUC mean:", round(cv_scores.mean(), 4))
    print("5-fold CV ROC-AUC std:", round(cv_scores.std(), 4))

    for key, value in metrics.items():
        if key == "confusion_matrix":
            print(key + ":")
            print(value)
        else:
            print(key + ":", round(value, 4))

    return model, metrics, cv_scores


if __name__ == "__main__":
    train_and_evaluate()
