# Part E: Agent, Tools and Memory

## Tool and agent implementation

- Implemented four tools in `src/tools.py`.
- Implemented the perceive, reason, act and observe flow in `src/agent.py`.
- Implemented conversation buffer, key facts and vector recall in `src/memory.py`.
- The prompt and deterministic mock LLM are reused from Part D.

## Agent rule table

| Condition | Action |
|---|---|
| Empty or whitespace-only message | Refuse; call no tool |
| Malformed order ID | Refuse; call no tool |
| Well-formed order ID | Get order details, then compensation and refund risk |
| Order ID not found | Call get_order_details once; stop |
| Lateness/compensation question with remembered order | Reuse remembered order; get details and compensation |
| Policy question without order ID | Search policy handbook |
| User asks about remembered facts | Use key facts as [MEMORY] context |
| User asks about an earlier conversation turn | Retrieve similar turns from vector memory |
| Greeting | Return greeting; call no tool |

## Required 12-turn scripted conversation


### Turn 1

**User:** Hi, I am Aarav from Pune.

**Copilot:** No policy found for this question.

**Tools called:** ['search_policy']

**Buffer:** 14/150 approximate tokens; 2 visible messages out of 2 total messages. Older messages dropped from prompt view: False.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "Hi, I am Aarav from Pune."}`; observation: `[{"chunk_id": "P09", "source": "P09", "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.", "score": 0.08950586435457329}, {"chunk_id": "P06", "source": "P06", "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.", "score": 0.0781271546512677}, {"chunk_id": "P01", "source": "P01", "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.", "score": 0.05752779165061345}]`


### Turn 2

**User:** My order ORD000266 was very late.

**Copilot:** Order ORD000266 was delivered in 134 minutes against a promised 30 minutes, a delay of 104 minutes. P01 compensation is INR 100. Refund risk probability is 0.998; high risk: True. [P01]

**Tools called:** ['get_order_details', 'check_delay_compensation', 'predict_refund_risk']

**Buffer:** 53/150 approximate tokens; 4 visible messages out of 4 total messages. Older messages dropped from prompt view: False.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `get_order_details`; input: `{"order_id": "ORD000266"}`; observation: `{"order_id": "ORD000266", "city": "Bengaluru", "payment_mode": "UPI", "promised_delivery_min": 30.0, "actual_delivery_min": 134.0, "delay_min": 104.0, "order_value_inr": 406.0, "membership_level": "Gold"}`

- Action: `check_delay_compensation`; input: `{"order_id": "ORD000266"}`; observation: `{"order_id": "ORD000266", "delay_min": 104.0, "compensation_inr": 100, "policy_id": "P01"}`

- Action: `predict_refund_risk`; input: `{"order_id": "ORD000266"}`; observation: `{"order_id": "ORD000266", "refund_risk_probability": 0.9978137207500617, "risk_threshold": 0.5, "high_refund_risk": true, "risk_label": "High Risk"}`


### Turn 3

**User:** Will I get any compensation for it?

**Copilot:** Order ORD000266 was delivered in 134 minutes against a promised 30 minutes, a delay of 104 minutes. P01 compensation is INR 100. Refund risk probability is 0.998; high risk: True. [P01]

**Tools called:** ['get_order_details', 'check_delay_compensation', 'predict_refund_risk']

**Buffer:** 93/150 approximate tokens; 6 visible messages out of 6 total messages. Older messages dropped from prompt view: False.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `get_order_details`; input: `{"order_id": "ORD000266"}`; observation: `{"order_id": "ORD000266", "city": "Bengaluru", "payment_mode": "UPI", "promised_delivery_min": 30.0, "actual_delivery_min": 134.0, "delay_min": 104.0, "order_value_inr": 406.0, "membership_level": "Gold"}`

- Action: `check_delay_compensation`; input: `{"order_id": "ORD000266"}`; observation: `{"order_id": "ORD000266", "delay_min": 104.0, "compensation_inr": 100, "policy_id": "P01"}`

- Action: `predict_refund_risk`; input: `{"order_id": "ORD000266"}`; observation: `{"order_id": "ORD000266", "refund_risk_probability": 0.9978137207500617, "risk_threshold": 0.5, "high_refund_risk": true, "risk_label": "High Risk"}`


### Turn 4

**User:** Also what is the refund timeline for UPI?

**Copilot:** ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]

**Tools called:** ['search_policy']

**Buffer:** 146/150 approximate tokens; 7 visible messages out of 8 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "Also what is the refund timeline for UPI?"}`; observation: `[{"chunk_id": "P02", "source": "P02", "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.", "score": 0.5638977080837357}, {"chunk_id": "P12", "source": "P12", "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.", "score": 0.3720736960231584}, {"chunk_id": "P05", "source": "P05", "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.", "score": 0.342565329151655}]`


### Turn 5

**User:** Can I use two promo codes next time?

**Copilot:** ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]

**Tools called:** ['search_policy']

**Buffer:** 144/150 approximate tokens; 6 visible messages out of 10 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "Can I use two promo codes next time?"}`; observation: `[{"chunk_id": "P08", "source": "P08", "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.", "score": 0.641566802344615}, {"chunk_id": "P06", "source": "P06", "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.", "score": 0.285912640170315}, {"chunk_id": "P09", "source": "P09", "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.", "score": 0.2817064804604282}]`


### Turn 6

**User:** How do I change my registered mobile number?

**Copilot:** ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]

**Tools called:** ['search_policy']

**Buffer:** 147/150 approximate tokens; 5 visible messages out of 12 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "How do I change my registered mobile number?"}`; observation: `[{"chunk_id": "P09", "source": "P09", "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.", "score": 0.636761047527744}, {"chunk_id": "P08", "source": "P08", "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.", "score": 0.10508747870344201}, {"chunk_id": "P10", "source": "P10", "text": "## P10 - App Problems\nFor crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.", "score": 0.09504417498470069}]`


### Turn 7

**User:** Do Gold members get free delivery?

**Copilot:** ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]

**Tools called:** ['search_policy']

**Buffer:** 142/150 approximate tokens; 6 visible messages out of 14 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "Do Gold members get free delivery?"}`; observation: `[{"chunk_id": "P11", "source": "P11", "text": "## P11 - Gold Membership Benefits\nGold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days.", "score": 0.7699940089949514}, {"chunk_id": "P06", "source": "P06", "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.", "score": 0.4506758977648994}, {"chunk_id": "P01", "source": "P01", "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.", "score": 0.30812815440065183}]`


### Turn 8

**User:** The app freezes on the cart page.

**Copilot:** ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]

**Tools called:** ['search_policy']

**Buffer:** 146/150 approximate tokens; 6 visible messages out of 16 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "The app freezes on the cart page."}`; observation: `[{"chunk_id": "P10", "source": "P10", "text": "## P10 - App Problems\nFor crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.", "score": 0.5539033497951011}, {"chunk_id": "P07", "source": "P07", "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.", "score": 0.1575817270300033}, {"chunk_id": "P06", "source": "P06", "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.", "score": 0.14841134448465285}]`


### Turn 9

**User:** What is the cancellation fee after the restaurant accepts?

**Copilot:** ## P07 - Order Cancellation An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]

**Tools called:** ['search_policy']

**Buffer:** 146/150 approximate tokens; 5 visible messages out of 18 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "What is the cancellation fee after the restaurant accepts?"}`; observation: `[{"chunk_id": "P07", "source": "P07", "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.", "score": 0.7850709669942479}, {"chunk_id": "P05", "source": "P05", "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.", "score": 0.37015646794276635}, {"chunk_id": "P04", "source": "P04", "text": "## P04 - Food Quality Complaints\nComplaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review.", "score": 0.3611246705926346}]`


### Turn 10

**User:** Is Cash on Delivery allowed for a 2500 rupee order?

**Copilot:** ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]

**Tools called:** ['search_policy']

**Buffer:** 149/150 approximate tokens; 5 visible messages out of 20 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- Action: `search_policy`; input: `{"query": "Is Cash on Delivery allowed for a 2500 rupee order?"}`; observation: `[{"chunk_id": "P06", "source": "P06", "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.", "score": 0.7241320240048751}, {"chunk_id": "P08", "source": "P08", "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.", "score": 0.3245987187823439}, {"chunk_id": "P11", "source": "P11", "text": "## P11 - Gold Membership Benefits\nGold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days.", "score": 0.25801112850563007}]`


### Turn 11

**User:** Remind me which order I complained about and what is my name?

**Copilot:** Your name is Aarav. The order you mentioned was ORD000266. Your city is Pune. [MEMORY]

**Tools called:** None

**Buffer:** 138/150 approximate tokens; 6 visible messages out of 22 total messages. Older messages dropped from prompt view: True.

**Recalled turns:** None explicitly requested.

**Trace:**

- No tools called.


### Turn 12

**User:** What did I ask earlier about changing my number?

**Copilot:** In turn 6, you asked: "How do I change my registered mobile number?" (similarity score: 0.5552). [MEMORY]

**Tools called:** None

**Buffer:** 107/150 approximate tokens; 6 visible messages out of 24 total messages. Older messages dropped from prompt view: True.

**Recalled turns:**

- Turn 6: "How do I change my registered mobile number?" (similarity 0.5552)

- Turn 11: "Remind me which order I complained about and what is my name?" (similarity 0.3059)

**Trace:**

- No tools called.


## Scenario evaluation

| # | User message | Tools called | Actual delay | Compensation | Expected | Match |
|---:|---|---|---:|---:|---:|---|
| 1 | ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation, predict_refund_risk | 104.0 | 100 | 100 | PASS |

**Scenario 1 answer:** Order ORD000266 was delivered in 134 minutes against a promised 30 minutes, a delay of 104 minutes. P01 compensation is INR 100. Refund risk probability is 0.998; high risk: True. [P01]

| 2 | Order ORD000047 arrived late | get_order_details, check_delay_compensation, predict_refund_risk | 58.0 | 50 | 50 | PASS |

**Scenario 2 answer:** Order ORD000047 was delivered in 99 minutes against a promised 41 minutes, a delay of 58 minutes. P01 compensation is INR 50. Refund risk probability is 0.950; high risk: True. [P01]

| 3 | ORD000009 reached after a long wait | get_order_details, check_delay_compensation, predict_refund_risk | 30.0 | 50 | 50 | PASS |

**Scenario 3 answer:** Order ORD000009 was delivered in 67 minutes against a promised 37 minutes, a delay of 30 minutes. P01 compensation is INR 50. Refund risk probability is 0.643; high risk: True. [P01]

| 4 | ORD000001 was a bit late | get_order_details, check_delay_compensation, predict_refund_risk | 29.0 | 0 | 0 | PASS |

**Scenario 4 answer:** Order ORD000001 was delivered in 60 minutes against a promised 31 minutes, a delay of 29 minutes. P01 compensation is INR 0. Refund risk probability is 0.434; high risk: False. [P01]

| 5 | ORD000002 was fine, just checking the status | get_order_details, check_delay_compensation, predict_refund_risk | 8.0 | 0 | 0 | PASS |

**Scenario 5 answer:** Order ORD000002 was delivered in 37 minutes against a promised 29 minutes, a delay of 8 minutes. P01 compensation is INR 0. Refund risk probability is 0.545; high risk: True. [P01]

| 6 | ORD999999 never reached me | get_order_details | — | — | not_found | PASS |

**Scenario 6 answer:** Sorry, I couldn't find that order. Please check the order ID and share the correct six-digit reference.

| 7 | Where is ORD00026? | None | — | — | malformed | PASS |

**Scenario 7 answer:** Sorry, that order ID does not look valid. Please share an ID in the format ORD followed by six digits.

| 8 | How long does a card refund take? | search_policy | — | — | P02 | PASS |

**Scenario 8 answer:** ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]


## Single-agent versus multiple agents

A single agent is appropriate for this capstone because the workflow has a small, clearly defined set of tools and a shared conversation memory. One agent can classify the request, validate an order ID, select tools, inspect results and produce a grounded response without the overhead of agent-to-agent coordination. A multi-agent design would become useful if the system expanded into independently managed specialist workflows, such as payments, delivery operations and account security. In that design, a triage agent would route the request to a specialist agent. The handoff would include the original message, session ID, customer and order facts, ticket category, relevant policy chunks and any tool observations. The specialist would return its answer, evidence and actions taken to the coordinating agent.

## Validation summary

- Scripted conversation turns completed: 12.

- Scenario tests passed: 8/8.

- Turn 11 answer includes remembered name/order: True.

- Turn 12 recalled turn 6: True.

- Turn 12 recall results: [{"turn_number": 6, "text": "How do I change my registered mobile number?", "score": 0.5552093199831123}, {"turn_number": 11, "text": "Remind me which order I complained about and what is my name?", "score": 0.30589888381620584}]

- Empty and malformed messages are validated before tool execution. Unknown well-formed IDs stop after the single order lookup.


## Final integration note

The care agent is exposed through the FastAPI `POST /ask` endpoint. Each request supplies a session ID so conversation memory remains associated with the relevant session. The agent can use order lookup, delivery-delay compensation, refund-risk prediction and policy retrieval tools to produce responses grounded in available order data and approved policy content.

The scripted validation completed 12 conversation turns and passed all 8 scenarios. Memory recall was verified across turns, including recall of an earlier question and the order discussed in the conversation.
