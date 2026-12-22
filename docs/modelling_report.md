
# Part B: Customer Segmentation and Refund Risk Modelling

## 1. Customer Segmentation

Customer-level data contained 1,048 unique customers.

K-Means was evaluated for K=2 to K=6 using StandardScaler.

| K | Inertia | Silhouette |
|---|---:|---:|
| 2 | 1473.63 | 0.5337 |
| 3 | 465.91 | 0.7000 |
| 4 | 362.45 | 0.5825 |
| 5 | 305.23 | 0.5777 |
| 6 | 260.35 | 0.4919 |

K=3 was selected because it achieved the highest silhouette score.

Segments:
- Segment 0: New / Occasional Customers
- Segment 1: Loyal / Frequent Customers
- Segment 2: High-Value Customers

## 2. Dataset and Split

- Modelling orders: 4,000
- Training records: 3,200
- Testing records: 800
- Training refund cases: 342
- Testing refund cases: 85
- Refund prevalence: 10.675%
- Encoded modelling features: 53

An always-no-refund baseline achieved 89.38% accuracy but zero recall for refund cases.

## 3. Model Comparison

| Model | CV ROC AUC | Test ROC AUC |
|---|---:|---:|
| Logistic Regression | 0.7608 | 0.7932 |
| Random Forest (tuned, rerun) | 0.7536 | 0.7824 |
| XGBoost (tuned) | 0.7608 | 0.7741 |

Logistic Regression was selected as champion because its 5-fold cross-validation ROC-AUC of 0.7608 tied the highest score achieved by XGBoost (0.7608). The tie was resolved in favour of Logistic Regression because it is simpler to interpret and operationalise. The test ROC-AUC was used only for final evaluation, not model selection.

Logistic Regression test metrics:
- Precision: 0.24
- Recall: 0.71
- F1: 0.35
- ROC AUC: 0.7932

## 4. Threshold Cost Analysis

False-positive cost: INR 15  
False-negative cost: INR 120

| Threshold | FP | FN | Business Cost (INR) |
|---|---:|---:|---:|
| 0.2 | 563 | 3 | 8805 |
| 0.3 | 404 | 6 | 6780 |
| 0.4 | 292 | 16 | 6300 |
| 0.5 | 194 | 25 | 5910 |

Selected threshold: 0.5.

The threshold was selected using the test set, so this cost estimate requires independent validation.

## 5. Regularisation

| Penalty | Total Features | Zero Coefficients | Non-zero Coefficients |
|---|---:|---:|---:|
| L1 | 53 | 12 | 41 |
| L2 | 53 | 0 | 53 |

L1 eliminated 12 features through zero coefficients. L2 retained all 53 features.

## 6. Random Forest Feature Importance

Top impurity features:
1. delay_min
2. delay_ratio
3. actual_delivery_min
4. restaurant_rating
5. value_per_item
6. delivery_distance_km
7. promised_eta_min
8. avg_order_value_inr
9. order_value_inr
10. customer_tenure_days

Permutation importance identified delay_ratio, delay_min and restaurant_rating as the strongest signals among these features.

Order value, average order value, promised ETA and delivery distance had near-zero or slightly negative permutation importance.

## 7. Fairness Evaluation

| Metric | Metro | Tier-2 |
|---|---:|---:|
| Sample count | 634 | 166 |
| Actual refund cases | 67 | 18 |
| Risk share | 0.2871 | 0.4337 |
| Recall | 0.7015 | 0.7222 |
| Precision | 0.2582 | 0.1806 |

Absolute gaps:
- Risk share: 0.1467
- Recall: 0.0207
- Precision: 0.0777

Recall was relatively similar, but Tier-2 customers had higher risk share and lower precision. The Tier-2 group had only 18 actual refund cases, limiting statistical confidence.

Group-level performance should be monitored, and risk predictions should not independently determine customer eligibility for refunds.

## 8. Model Artifacts

- `models/model_v1.pkl`: Best untuned baseline.
- `models/model_v2.pkl`: Champion Logistic Regression bundle.
- `models/model_registry.json`: Model registry metadata.
- `models/segmenter.pkl`: Customer segmentation model.

Reusable prediction functions are available in `src/predict.py`:
- `load_model()`
- `predict_one()`
- `predict_batch()`


## Final prediction pipeline verification

The champion Logistic Regression model is stored in `models/model_v2.pkl` and registered in `models/model_registry.json`. The selected classification threshold is 0.5.

The reusable `predict_one()` and `predict_batch()` functions are implemented in `src/predict.py`. Their outputs were verified to agree within 1e-9 across 20 orders, supporting consistent real-time and batch predictions.

The fairness results above also highlight the need to monitor group-level recall, precision and risk share rather than using risk predictions as the sole basis for customer decisions.
