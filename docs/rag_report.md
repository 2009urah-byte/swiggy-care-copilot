# Part D — Retrieval-Augmented Generation (RAG)

## 1. Chunking

The policy document contains 12 policy sections, identified by P01–P12.

- Section-based chunking: 12 chunks.
- Fixed-size chunking: 15 chunks.
- Section-based chunks preserve policy boundaries and policy IDs.
- Fixed-size chunks split the document at character boundaries, which can divide sentences and words.

## 2. Retrieval evaluation

Twelve policy questions were evaluated against the expected policy IDs.

| Retrieval method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section-based semantic retrieval | 10/12 (83.3%) | 11/12 (91.7%) |
| Fixed-size semantic retrieval | 0/12 (0%) | 1/12 (8.3%) |
| Keyword retrieval | 5/12 (41.7%) | 8/12 (66.7%) |

Section-based semantic retrieval performed best. Preserving complete policy sections gives the retriever coherent context and avoids the fragmentation introduced by fixed-size chunks.

Two section-based top-1 retrieval errors occurred:
- The late-delivery question expected P01 but retrieved P04.
- The unresolved-issue escalation question expected P12 but retrieved P03.

## 3. Similarity threshold and hallucination test

The selected minimum similarity threshold is:

`MIN_SCORE = 0.20717820494061434`

Threshold evidence from the 15-question test set:

- Lowest in-scope similarity score: 0.276282.
- Highest out-of-scope similarity score: 0.138074.
- A separating threshold exists between these values.

Results:

| Test | Result |
|---|---:|
| Correct policy IDs | 10/12 (83.3%) |
| Correct out-of-scope refusals | 3/3 (100%) |
| In-scope questions wrongly refused | 0 |

The system returned the exact refusal:
`No policy found for this question.`

for all three out-of-scope questions.

The two incorrect in-scope policy IDs are retrieval-ranking errors. They are not out-of-scope hallucinations.

## 4. Prompt construction and mock LLM

The prompt contains:
- Goal
- Context
- Conversation history
- Constraint
- Format
- Examples

Retrieved policy context is tagged with its policy ID. The mock LLM uses the first context chunk and appends its source ID. If context is missing or marked insufficient, it returns the exact refusal message.

The mock LLM is deterministic and does not call an external language model.

## 5. RAG versus fine-tuning

RAG retrieves relevant policy information at query time and provides it as context to the answer generator. Policy updates can be made by updating the policy document and rebuilding the retrieval store. Fine-tuning changes model parameters using training examples and is more suitable for teaching consistent behaviour or task-specific patterns. RAG is preferable for this policy assistant because policy information can change and answers should be traceable to policy IDs. Fine-tuning alone does not guarantee that answers use the latest policy. The two approaches can also be combined.

## 6. Limitations

- Two of the twelve in-scope questions retrieved the wrong top-1 policy.
- Similarity scores are not a guarantee of semantic correctness.
- The mock LLM is a deterministic demonstration, not a production language model.
- Evaluation results are based on the specified 12 in-scope and 3 out-of-scope questions.


## Fixed-Size Chunking: Boundary Examples

The fixed-size chunker divides the policy handbook into blocks of 200 characters,
without considering sentence or word boundaries. This can split important
information across chunks and make retrieval less reliable.

**Three actual boundary examples from the policy handbook:**

1. **Character 200 — Mid-sentence**
   - Before: `s a 50 INR wallet credit. When it arrives 60 minutes or`
   - After: ` more after the promised ETA, the credit is 100 INR. Cr`
   - The phrase "60 minutes or more" is split across two chunks.

2. **Character 400 — Mid-word**
   - Before: `Timelines\nApproved refunds go back to the original paym`
   - After: `ent method. Wallet refunds are instant, UPI refunds tak`
   - The word "payment" is split into "paym" and "ent".

3. **Character 600 — Mid-word**
   - Before: ` when the refund is approved, not when the order was pl`
   - After: `aced.\n\n## P03 - Missing or Wrong Items\nA missing or inc`
   - The word "placed" is split into "pl" and "aced"; the next policy section also begins in the same chunk.

These examples demonstrate that fixed-size chunking can break words, sentences,
and policy context. Section-based chunking preserves complete policy sections,
making it more suitable for this policy handbook.


## Embedding and Cosine Similarity Verification

- Section embedding matrix: **(12, 384)**
- Fixed-size embedding matrix: **(15, 384)**
- Embedding model: `all-MiniLM-L6-v2`
- Maximum absolute difference between the manual cosine similarity implementation and scikit-learn: **5.9604645e-08**
- Required tolerance: **1e-6**
- Result: **Passed**.

## Retrieval Evaluation: All 12 Questions

| # | Expected | Section top-1 | Fixed-size top-1 | Keyword top-1 |
|---|---|---|---|---|
| 1 | P01 | P04 | FIXED_800 | P04 |
| 2 | P02 | P02 | FIXED_400 | P05 |
| 3 | P03 | P03 | FIXED_600 | P01 |
| 4 | P04 | P04 | FIXED_800 | P04 |
| 5 | P05 | P05 | FIXED_1000 | P02 |
| 6 | P06 | P06 | FIXED_1400 | P01 |
| 7 | P07 | P07 | FIXED_1600 | P07 |
| 8 | P08 | P08 | FIXED_1800 | P01 |
| 9 | P09 | P09 | FIXED_2000 | P09 |
| 10 | P10 | P10 | FIXED_2400 | P10 |
| 11 | P11 | P11 | FIXED_1400 | P11 |
| 12 | P12 | P03 | FIXED_2800 | P02 |

### Retrieval Metrics

| Method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section semantic retrieval | 10/12 (83.3%) | 11/12 (91.7%) |
| Fixed-size semantic retrieval | 0/12 (0%) | 1/12 (8.3%) |
| Keyword baseline | 5/12 (41.7%) | 8/12 (66.7%) |

### Vocabulary Gaps and Semantic Retrieval Failures

- **Question 2:** Keyword baseline misses the bank-account and cancellation wording associated with refund timelines.
- **Question 3:** "Raita" is a specific missing-item example; the policy uses broader missing or incorrect item terminology.
- **Question 5:** The query describes a UPI debit and failed order, while the policy describes failed-payment reversal.
- **Question 6:** The query says cash and a 3000-rupee order; the policy uses COD and an order-value limit.
- **Question 8:** The query says two coupons together; the policy describes promo-code combination restrictions.
- **Question 1 semantic miss:** The wording about food arriving after an hour can overlap with food-quality language, causing P04 to rank above the late-delivery policy P01.
- **Question 12 semantic miss:** The query describes an unresolved issue over three days. Its escalation meaning is not strongly represented by the retrieved wording, so P03 ranks above P12.

## Hallucination Check: Top-1 Scores for All 15 Queries

| Query | Expected | Top policy | Top-1 score |
|---|---|---|---:|
| Late delivery after an hour | P01 | P04 | 0.445999 |
| Refund timelines | P02 | P02 | 0.533959 |
| Missing item | P03 | P03 | 0.307988 |
| Cold food | P04 | P04 | 0.276282 |
| Failed UPI payment | P05 | P05 | 0.519016 |
| COD order of 3000 rupees | P06 | P06 | 0.550656 |
| Order cancellation | P07 | P07 | 0.408788 |
| Coupon stacking | P08 | P08 | 0.424650 |
| New SIM and registered number | P09 | P09 | 0.490538 |
| App cart freeze | P10 | P10 | 0.530621 |
| Gold delivery fee | P11 | P11 | 0.662287 |
| Unresolved issue for three days | P12 | P03 | 0.332237 |
| Capital of Australia (out of scope) | OOS | P11 | 0.020693 |
| Laptop recommendation (out of scope) | OOS | P10 | 0.138074 |
| Mutual-fund investment (out of scope) | OOS | P02 | 0.046191 |

The selected `MIN_SCORE` is **0.20717820494061434**. The lowest in-scope top-1 score was **0.276282**, while the highest out-of-scope top-1 score was **0.138074**. The threshold was selected between these observed score ranges.

- Correct policy IDs returned: **10/12**
- Out-of-scope questions correctly refused: **3/3**
- In-scope questions wrongly refused: **0**

The two in-scope errors are retrieval-ranking errors: the late-delivery query retrieves P04 instead of P01, and the unresolved-issue query retrieves P03 instead of P12.

## RAG Versus Fine-Tuning

1. The care-policy handbook can change frequently as refund rules, compensation limits, and eligibility conditions are updated.
2. RAG retrieves the latest policy text at query time instead of storing policy facts only in model parameters.
3. Updating a policy therefore requires updating the source handbook and rebuilding the retrieval store, rather than retraining a model.
4. This is especially useful when numerical thresholds, such as the 30-minute and 60-minute delay limits, change.
5. Retrieved policy chunks also provide source IDs that can be cited in customer-care answers.
6. Fine-tuning is more appropriate for learning patterns from labelled examples than for keeping changing policy facts current.
7. In Part C, the trained ticket-classification model is better than retrieval for assigning a support ticket to one of the six predefined categories.
8. It learns category patterns from labelled tickets, whereas policy retrieval finds relevant handbook passages rather than learning a classification boundary.


## Final evaluation summary

The retrieval evaluation covered 15 queries, including 12 in-scope policy questions and 3 out-of-scope questions. The selected minimum score threshold was 0.20717820494061434.

The system returned the correct policy ID for 10 of 12 in-scope queries, correctly refused all 3 out-of-scope queries, and wrongly refused none of the in-scope queries. The two incorrect policy rankings are documented above and remain known limitations.

The care agent uses retrieved policy content and source IDs to ground customer-facing answers. Policy updates can be incorporated by updating the handbook and rebuilding the retrieval store, without fine-tuning the language model.
