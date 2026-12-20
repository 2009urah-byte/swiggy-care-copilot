# Exploratory Data Analysis Findings

## 1. Five-number summary

| Variable | Minimum | Q1 (25%) | Median | Q3 (75%) | Maximum |
|---|---:|---:|---:|---:|---:|
| order_value_inr | 95 | 245 | 311 | 429 | 8874 |
| delivery_distance_km | 0.4 | 2.4 | 3.7 | 5.4 | 14.0 |
| actual_delivery_min | 13 | 39 | 49 | 59 | 290 |
| restaurant_rating | 2.5 | 3.8 | 4.1 | 4.4 | 5.0 |

## 2. Most skewed variable

`order_value_inr` is the most strongly right-skewed variable. Its maximum value
of ₹8,874 is much higher than its median of ₹311. This suggests a small number
of unusually high-value orders create a long right tail in the distribution.

## 3. IQR outlier counts

Outliers were identified using the 1.5 × IQR rule.

| Variable | Outlier count |
|---|---:|
| order_value_inr | 410 |
| delivery_distance_km | 105 |
| actual_delivery_min | 105 |
| restaurant_rating | 23 |

## 4. Correlation with refund_requested

| Numeric variable | Correlation |
|---|---:|
| actual_delivery_min | 0.332252 |
| restaurant_rating | -0.119980 |
| order_hour | 0.078369 |
| items_count | 0.050330 |
| avg_order_value_inr | 0.036616 |
| orders_last_90d | -0.036409 |
| customer_tenure_days | -0.017518 |
| delivery_distance_km | 0.016058 |
| promised_eta_min | 0.014324 |
| customer_age | -0.007210 |
| order_value_inr | 0.003169 |

Actual delivery time has the strongest positive correlation with refund
requests. Restaurant rating has the strongest negative correlation.

## 5. Refund rate by city tier

| City tier | Orders | Refund rate |
|---|---:|---:|
| Metro | 3183 | 10.05% |
| Tier-2 | 817 | 13.10% |

Tier-2 orders have a higher observed refund rate than Metro orders.

## 6. Refund rate by payment mode

| Payment mode | Orders | Refund rate |
|---|---:|---:|
| Card | 743 | 10.77% |
| Cash on Delivery | 694 | 12.10% |
| UPI | 2157 | 10.06% |
| Wallet | 406 | 11.33% |

Cash on Delivery has the highest observed refund rate among the payment modes.

## 7. Refund rate by weather

| Weather | Orders | Refund rate |
|---|---:|---:|
| Clear | 3230 | 9.72% |
| Rain | 770 | 14.68% |

Orders during rainy weather have a higher observed refund rate than orders
during clear weather.

## 8. Interpretation and limitations

The correlations and group refund rates describe associations in this
synthetic dataset. They do not establish causal relationships. Actual delivery
time is the strongest observed numeric correlate of refund requests.
Rainy weather and Tier-2 city orders also show higher group refund rates.
These patterns should be investigated further during modelling.

All statistics above were calculated using the 4,000 deduplicated orders.
