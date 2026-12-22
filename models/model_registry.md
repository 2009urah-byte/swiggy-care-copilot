# Model Registry

| Version | File | Training data | Model type | Key hyperparameters | Test ROC-AUC | Test F1 | Date |
|---|---|---|---|---|---:|---:|---|
| v1 | model_v1.pkl | data/processed/orders_model.csv | Logistic Regression Pipeline | StandardScaler, C=1.0, L2, class_weight=balanced, max_iter=1000, random_state=42 | 0.7932 | 0.3540 | 2026-12-22 |
| v2 | model_v2.pkl | data/processed/orders_model.csv | Logistic Regression Pipeline | StandardScaler, C=1.0, L2, class_weight=balanced, max_iter=1000, random_state=42, threshold=0.5 | 0.7932 | 0.3540 | 2026-12-22 |

## Notes

- Both saved artifacts currently produce identical predictions on the verified 800-row test split.
- The reported test metrics are accuracy 0.7262, precision 0.2362, recall 0.7059, F1 0.3540 and ROC-AUC 0.7932.
- The model artifacts were inspected and evaluated without being overwritten.
- The available saved artifacts do not preserve the full Random Forest and XGBoost tuning experiment outputs. Those experiments are not claimed as reproducible by the current training script.
