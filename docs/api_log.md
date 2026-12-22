# Swiggy Care Copilot API Test Log

**Server start command:**
```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```

**Testing method:** FastAPI TestClient; response times measured using `time.perf_counter()`.

## GET /health

### Health check

**Request**
```json
{}
```
**HTTP status:** 200  
**Response time:** 141.40 ms

**Response**
```json
{
  "status": "healthy",
  "model_version": "model_v2",
  "model_name": "Logistic Regression"
}
```

## POST /predict-risk

### Valid prediction — ORD001627

**Request**
```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```
**HTTP status:** 200  
**Response time:** 77.76 ms

**Response**
```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "refund_risk_probability": 0.6265518798970193,
  "threshold": 0.5,
  "high_refund_risk": true,
  "risk_label": "High Risk"
}
```

### Invalid prediction — missing customer_id

**Request**
```json
{
  "order_id": "ORD001627",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```
**HTTP status:** 422  
**Response time:** 7.06 ms

**Response**
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_id"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "order_date": "2026-03-16",
        "order_hour": 22,
        "city": "Mumbai",
        "city_tier": "Metro",
        "cuisine_category": "Biryani",
        "membership_level": "Silver",
        "payment_mode": "UPI",
        "weather": "Clear",
        "items_count": 4,
        "order_value_inr": 864,
        "delivery_distance_km": 3.0,
        "promised_eta_min": 33,
        "actual_delivery_min": 57,
        "restaurant_rating": 3.4,
        "customer_age": 29.0,
        "customer_tenure_days": 654,
        "orders_last_90d": 4,
        "avg_order_value_inr": 766,
        "is_high_value_order": true
      }
    }
  ]
}
```

### Valid prediction — test 2

**Request**
```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_high_value_order": false
}
```
**HTTP status:** 200  
**Response time:** 68.40 ms

**Response**
```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "refund_risk_probability": 0.27508624925984626,
  "threshold": 0.5,
  "high_refund_risk": false,
  "risk_label": "Low Risk"
}
```

### Valid prediction — test 3

**Request**
```json
{
  "order_id": "ORD003630",
  "customer_id": "C0361",
  "order_date": "2026-02-27",
  "order_hour": 23,
  "city": "Delhi",
  "city_tier": "Metro",
  "cuisine_category": "Fast Food",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 3,
  "order_value_inr": 241,
  "delivery_distance_km": 3.4,
  "promised_eta_min": 25,
  "actual_delivery_min": 25,
  "restaurant_rating": 4.1,
  "customer_age": 35.0,
  "customer_tenure_days": 555,
  "orders_last_90d": 15,
  "avg_order_value_inr": 290,
  "is_high_value_order": false
}
```
**HTTP status:** 200  
**Response time:** 75.29 ms

**Response**
```json
{
  "order_id": "ORD003630",
  "customer_id": "C0361",
  "refund_risk_probability": 0.17058975046551558,
  "threshold": 0.5,
  "high_refund_risk": false,
  "risk_label": "Low Risk"
}
```

## POST /triage

### Late delivery

**Request**
```json
{
  "ticket_text": "My food delivery is very late"
}
```
**HTTP status:** 200  
**Response time:** 45921.74 ms

**Response**
```json
{
  "category": "late_delivery",
  "confidence": 0.7915282845497131
}
```

### Refund request

**Request**
```json
{
  "ticket_text": "I want a refund because my order was damaged"
}
```
**HTTP status:** 200  
**Response time:** 870.31 ms

**Response**
```json
{
  "category": "refund_status",
  "confidence": 0.8919580578804016
}
```

### Invalid empty ticket

**Request**
```json
{
  "ticket_text": ""
}
```
**HTTP status:** 422  
**Response time:** 17.70 ms

**Response**
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "ticket_text"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

## POST /ask

### Greeting

**Request**
```json
{
  "message": "Hi, I need help with my Swiggy order",
  "session_id": "test_session_001"
}
```
**HTTP status:** 200  
**Response time:** 2582.41 ms

**Response**
```json
{
  "session_id": "test_session_001",
  "answer": "## P12 - Escalation A ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection. [P12]",
  "trace": [
    {
      "thought": "Ticket category predicted as wrong_or_missing_item (confidence 0.648). No order ID is present. Search the policy handbook for a grounded answer.",
      "action": "search_policy",
      "action_input": {
        "query": "Hi, I need help with my Swiggy order"
      },
      "observation": [
        {
          "chunk_id": "P12",
          "source": "P12",
          "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.",
          "score": 0.20911189238738165
        },
        {
          "chunk_id": "P07",
          "source": "P07",
          "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.",
          "score": 0.1925019134883573
        },
        {
          "chunk_id": "P08",
          "source": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.",
          "score": 0.1905490407992658
        }
      ]
    }
  ]
}
```

### Policy question

**Request**
```json
{
  "message": "What is the compensation policy for delayed orders?",
  "session_id": "test_session_001"
}
```
**HTTP status:** 200  
**Response time:** 1520.41 ms

**Response**
```json
{
  "session_id": "test_session_001",
  "answer": "## P01 - Late Delivery Compensation When an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request. [P01]",
  "trace": [
    {
      "thought": "Ticket category predicted as late_delivery (confidence 0.504). No order ID is present. Search the policy handbook for a grounded answer.",
      "action": "search_policy",
      "action_input": {
        "query": "What is the compensation policy for delayed orders?"
      },
      "observation": [
        {
          "chunk_id": "P01",
          "source": "P01",
          "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.",
          "score": 0.5913068200399332
        },
        {
          "chunk_id": "P12",
          "source": "P12",
          "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.",
          "score": 0.4599131886529592
        },
        {
          "chunk_id": "P03",
          "source": "P03",
          "text": "## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
          "score": 0.4137893105023858
        }
      ]
    }
  ]
}
```

### Invalid missing session_id

**Request**
```json
{
  "message": "I need help with my order"
}
```
**HTTP status:** 422  
**Response time:** 17.02 ms

**Response**
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "session_id"
      ],
      "msg": "Field required",
      "input": {
        "message": "I need help with my order"
      }
    }
  ]
}
```


## Batch versus real-time prediction benchmark

### Measured performance

| Mode | Number of predictions | Total time | Average per order |
|---|---:|---:|---:|
| Single (`predict_one`) | 100 | 5.8020 seconds | 58.0197 ms |
| Batch (`predict_batch`) | 4,000 | 0.2011 seconds | 0.0503 ms |

### Prediction agreement

The first 20 orders were independently scored using `predict_one` and compared
against the in-memory probabilities returned by `predict_batch`.

- Orders compared: 20
- Maximum absolute probability difference: 0.000000000000
- Acceptance tolerance: 1e-9
- Result: PASSED

### Recommended usage

- Real-time prediction should use `predict_one` when a customer contacts care and an immediate order-risk estimate is required.
- Batch prediction should use `predict_batch` for nightly screening of thousands of orders to identify potentially high-risk cases proactively.
- Batch processing is substantially faster per order because it processes records together rather than repeatedly performing individual prediction calls.
- Both modes produce matching probabilities within the required numerical tolerance.


## Automated test verification

Test command:
`python -m unittest discover -s tests -v`

All 5 automated tests passed:
- Health endpoint response.
- Invalid risk prediction payload rejection.
- Empty ticket rejection.
- Missing session ID rejection.
- Single and batch prediction agreement across 20 orders within 1e-9 tolerance.

Result: 5 tests passed, 0 failures.
