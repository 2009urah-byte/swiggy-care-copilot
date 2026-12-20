# Data Audit and Cleaning Report

## 1. Raw dataset overview

- Raw orders shape: (4080, 21)
- Exact duplicate rows: 80
- Cleaned orders shape: (4000, 22)
- Missing values after cleaning: 0
- Duplicate order IDs after cleaning: 0

## 2. Raw missing-value audit

| Column | Missing values |
|---|---:|
| order_id | 0 |
| customer_id | 0 |
| order_date | 0 |
| order_hour | 0 |
| city | 0 |
| city_tier | 0 |
| cuisine_category | 0 |
| membership_level | 0 |
| payment_mode | 0 |
| weather | 0 |
| items_count | 0 |
| order_value_inr | 0 |
| delivery_distance_km | 0 |
| promised_eta_min | 0 |
| actual_delivery_min | 0 |
| restaurant_rating | 169 |
| customer_age | 195 |
| customer_tenure_days | 0 |
| orders_last_90d | 0 |
| avg_order_value_inr | 0 |
| refund_requested | 0 |

The raw dataset contained missing values in restaurant_rating and customer_age.
Other columns had no missing values.

## 3. Cleaning decisions

- Exact duplicate rows were removed using drop_duplicates(keep="first").
- order_date was converted to datetime using the explicit day-month-year format.
- Missing restaurant_rating values were filled using the column median.
- Missing customer_age values were filled using the column median.
- Median imputation was selected because it is less sensitive to extreme values
  than the mean.
- High-value orders were flagged using the 1.5 × IQR rule. They were not
  deleted because unusual orders can be valid business observations.

After cleaning, the dataset contained 4,000 rows, no missing values, and no
duplicate order IDs.

## 4. High-value order flag

The is_high_value_order column identifies order values outside the IQR fences.
A total of {clean['is_high_value_order'].sum()} orders were flagged.

The IQR rule identifies statistical outliers; it does not imply that these
orders are incorrect or should be removed.

## 5. Feature engineering decisions

The feature-engineered dataset contains {features.shape[0]} rows and
{features.shape[1]} columns.

### Date features

- order_month: month extracted from order_date.
- order_dayofweek: day of week, where Monday is 0.
- is_weekend: 1 for Saturday or Sunday, otherwise 0.

### Derived numerical features

- delay_min: actual_delivery_min minus promised_eta_min.
- delay_ratio: actual_delivery_min divided by promised_eta_min.
- value_per_item: order_value_inr divided by items_count.

### Distance bands

Distance was divided into manually selected bands:

- near: up to 2 km
- medium: above 2 km and up to 5 km
- far: above 5 km and up to 8 km
- very_far: above 8 km

### Membership encoding

Membership was encoded ordinally because the levels have a natural order:

- Basic = 0
- Silver = 1
- Gold = 2

Alphabetical encoding would not reliably represent membership progression.

### One-hot encoding

One-hot encoding was applied to:

- city_tier
- cuisine_category
- payment_mode
- weather

This avoids assigning artificial numerical order to nominal categories.

### Scaling

Features were not scaled in the feature-engineering function. Scaling will
be performed inside the modelling pipeline and fitted only on training data.
This prevents information from the test set leaking into preprocessing.

## 6. Known simplifications and limitations

Cleaning imputation statistics and manually selected distance bands were
derived using the available dataset before the modelling split. This is a
known simplification. Model scaling and learned preprocessing will be fitted
on training data only.

Outliers were retained and flagged rather than removed, preserving potentially
valid business cases for later analysis.


## 7. Raw column data types

| Column | Data type |
| --- | --- |
| order_id | object |
| customer_id | object |
| order_date | object |
| order_hour | int64 |
| city | object |
| city_tier | object |
| cuisine_category | object |
| membership_level | object |
| payment_mode | object |
| weather | object |
| items_count | int64 |
| order_value_inr | int64 |
| delivery_distance_km | float64 |
| promised_eta_min | int64 |
| actual_delivery_min | int64 |
| restaurant_rating | float64 |
| customer_age | float64 |
| customer_tenure_days | int64 |
| orders_last_90d | int64 |
| avg_order_value_inr | int64 |
| refund_requested | int64 |

## 8. Raw missing values by column

| Column | Missing values |
| --- | --- |
| order_id | 0 |
| customer_id | 0 |
| order_date | 0 |
| order_hour | 0 |
| city | 0 |
| city_tier | 0 |
| cuisine_category | 0 |
| membership_level | 0 |
| payment_mode | 0 |
| weather | 0 |
| items_count | 0 |
| order_value_inr | 0 |
| delivery_distance_km | 0 |
| promised_eta_min | 0 |
| actual_delivery_min | 0 |
| restaurant_rating | 169 |
| customer_age | 195 |
| customer_tenure_days | 0 |
| orders_last_90d | 0 |
| avg_order_value_inr | 0 |
| refund_requested | 0 |

## 9. Raw numeric descriptive statistics

| Column | count | mean | std | min | 25% | 50% | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| order_hour | 4080.0 | 17.283 | 3.78 | 10.0 | 14.0 | 18.0 | 20.0 | 23.0 |
| items_count | 4080.0 | 3.589 | 1.584 | 1.0 | 2.0 | 3.0 | 5.0 | 9.0 |
| order_value_inr | 4080.0 | 397.344 | 370.4 | 95.0 | 244.75 | 312.0 | 430.0 | 8874.0 |
| delivery_distance_km | 4080.0 | 4.132 | 2.369 | 0.4 | 2.4 | 3.7 | 5.4 | 14.0 |
| promised_eta_min | 4080.0 | 36.512 | 9.917 | 15.0 | 29.0 | 35.0 | 42.0 | 80.0 |
| actual_delivery_min | 4080.0 | 50.958 | 18.84 | 13.0 | 39.0 | 49.0 | 59.0 | 290.0 |
| restaurant_rating | 3911.0 | 4.084 | 0.492 | 2.5 | 3.7 | 4.1 | 4.4 | 5.0 |
| customer_age | 3885.0 | 40.798 | 13.889 | 18.0 | 28.0 | 41.0 | 53.0 | 65.0 |
| customer_tenure_days | 4080.0 | 557.574 | 293.422 | 3.0 | 417.75 | 588.0 | 755.0 | 1309.0 |
| orders_last_90d | 4080.0 | 10.913 | 5.775 | 1.0 | 5.0 | 13.0 | 15.0 | 22.0 |
| avg_order_value_inr | 4080.0 | 370.72 | 184.174 | 156.0 | 262.0 | 298.5 | 355.0 | 963.0 |
| refund_requested | 4080.0 | 0.107 | 0.309 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 |
