# Part C — Ticket Text Classification

## 1. Text cleaning and preprocessing

The ticket dataset contains 900 records across six categories.

The `clean_text(s)` function performs the following operations:
1. Converts text to lowercase.
2. Removes web addresses.
3. Removes user mentions and hashtags.
4. Removes order references such as order #ORD000123.
5. Removes punctuation and digits.
6. Tokenizes the remaining text into words.

The `preprocess(s)` function additionally removes English stop words and applies
WordNet lemmatization.

### Five original tickets and cleaned forms

| ticket_text                                                                           | cleaned_text                                                                      |
|:--------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT                   | got paneer instead of chicken wrong item delivered this is urgent                 |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT                     | card was charged and the app says payment pending this is urgent                  |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474       | incomplete order delivered the raita is absent                                    |
| order delayed by almost an hour, nobody is updating me, thanks                        | order delayed by almost an hour nobody is updating me thanks                      |

### Lemmatization versus stemming

Lemmatization was selected because it preserves recognisable words and produces
more interpretable tokens. Stemming can truncate words into forms that are not
complete dictionary words.

Examples where the two methods differ:

| Original word   | Lemmatized   | Stemmed    |
|:----------------|:-------------|:-----------|
| promised        | promised     | promis     |
| disappointed    | disappointed | disappoint |
| delivered       | delivered    | deliv      |
| charged         | charged      | charg      |
| pending         | pending      | pend       |
| incomplete      | incomplete   | incomplet  |
| delayed         | delayed      | delay      |
| updating        | updating     | updat      |
| thanks          | thanks       | thank      |
| debited         | debited      | debit      |
| confirmed       | confirmed    | confirm    |
| quality         | quality      | qualiti    |
| terrible        | terrible     | terribl    |
| kindly          | kindly       | kindli     |
| resolve         | resolve      | resolv     |

## 2. Bag of Words and TF-IDF

Both vectorizers were fitted on the preprocessed ticket corpus.

| Measure | Bag of Words | TF-IDF |
|---|---:|---:|
| Vocabulary size | 178 | 178 |
| Matrix shape | (900, 178) | (900, 178) |
| Zero-cell percentage | 96.26% | 96.26% |

The high percentage of zero cells indicates that the document-term matrices
are sparse. Most tickets contain only a small portion of the complete vocabulary.

### Manual TF-IDF calculation

For the ticket:

"I was promised a refund but nothing has come back to my account, very disappointed!!!"

The preprocessed document is:

`promised refund come account disappointed`

For the term `refund`:

- Term frequency = 1 / 5 = 0.2
- Total documents = 900
- Documents containing refund = 129
- Inverse document frequency = ln(900 / 129) = 1.942582

Therefore:

TF-IDF = 0.2 × 1.942582 = **0.388516**

The five highest-scoring terms for this ticket were:

| Term | TF-IDF |
|---|---:|
| come | 0.716704 |
| promised | 0.562682 |
| account | 0.522548 |
| disappointed | 0.507943 |
| refund | 0.388516 |

## 3. Class balance

The dataset is perfectly balanced:

| Category | Number of tickets |
|---|---:|
| refund_status | 150 |
| wrong_or_missing_item | 150 |
| payment_failure | 150 |
| late_delivery | 150 |
| app_or_account | 150 |
| food_quality | 150 |
| **Total** | **900** |

## 4. Classifier 1 — TF-IDF and Logistic Regression

An 80/20 stratified train-test split was used with random_state=42.

- Training samples: 720
- Testing samples: 180
- Test support: 30 per category
- Vectorizer: TF-IDF
- Classifier: Logistic Regression
- Maximum iterations: 2000
- C: 5

The TF-IDF vectorizer was fitted only on the training data through a
scikit-learn Pipeline.

### Classification metrics

| Category              |   Precision |   Recall |     F1 |
|:----------------------|------------:|---------:|-------:|
| app_or_account        |      0.931  |   0.9    | 0.9153 |
| food_quality          |      1      |   0.9667 | 0.9831 |
| late_delivery         |      0.9355 |   0.9667 | 0.9508 |
| payment_failure       |      0.9375 |   1      | 0.9677 |
| refund_status         |      0.9643 |   0.9    | 0.931  |
| wrong_or_missing_item |      0.9355 |   0.9667 | 0.9508 |

- Accuracy: 0.9500
- Macro-F1: **0.9498**

### Confusion matrix

|                       |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:----------------------|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| app_or_account        |               27 |              0 |               1 |                 1 |               1 |                       0 |
| food_quality          |                0 |             29 |               0 |                 0 |               0 |                       1 |
| late_delivery         |                1 |              0 |              29 |                 0 |               0 |                       0 |
| payment_failure       |                0 |              0 |               0 |                30 |               0 |                       0 |
| refund_status         |                1 |              0 |               0 |                 1 |              27 |                       1 |
| wrong_or_missing_item |                0 |              0 |               1 |                 0 |               0 |                      29 |

The trained pipeline was saved as `models/ticket_tfidf_v1.pkl`.

## 5. Classifier 2 — Sentence Embeddings and PyTorch

The lightly cleaned ticket text was encoded using the
`all-MiniLM-L6-v2` sentence-transformer model.

- Training embedding shape: (720, 384)
- Testing embedding shape: (180, 384)
- Input features: 384
- Hidden layer: 128 neurons
- Activation: ReLU
- Dropout: 0.3
- Output classes: 6
- Loss function: CrossEntropyLoss
- Optimizer: Adam
- Learning rate: 0.001
- Weight decay: 0.0001
- Epochs: 120

Dropout was used as regularization to reduce the risk of overfitting.
The model was trained using raw logits and integer-encoded category labels.
Evaluation was performed in evaluation mode with gradient calculation disabled.

### Training loss

|   Epoch |   Training Loss |
|--------:|----------------:|
|      10 |        1.69192  |
|      20 |        1.5253   |
|      30 |        1.30416  |
|      40 |        1.05337  |
|      50 |        0.797748 |
|      60 |        0.590519 |
|      70 |        0.432337 |
|      80 |        0.340051 |
|      90 |        0.267961 |
|     100 |        0.222043 |
|     110 |        0.196057 |
|     120 |        0.169775 |

Training loss decreased from 1.691921 at epoch 10 to 0.169775 at epoch 120.
This indicates that the network learned patterns in the training data.
The test accuracy remained high at 95.56%, so there is no obvious evidence of
severe overfitting from the reported results, although training loss alone
cannot establish the absence of overfitting.

### Classification metrics

| Category              |   Precision |   Recall |     F1 |
|:----------------------|------------:|---------:|-------:|
| app_or_account        |      0.9062 |   0.9667 | 0.9355 |
| food_quality          |      1      |   0.9333 | 0.9655 |
| late_delivery         |      0.9655 |   0.9333 | 0.9492 |
| payment_failure       |      0.9677 |   1      | 0.9836 |
| refund_status         |      0.9333 |   0.9333 | 0.9333 |
| wrong_or_missing_item |      0.9667 |   0.9667 | 0.9667 |

- Accuracy: 0.9556
- Macro-F1: **0.9556**

### Confusion matrix

|                       |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:----------------------|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| app_or_account        |               29 |              0 |               0 |                 1 |               0 |                       0 |
| food_quality          |                1 |             28 |               0 |                 0 |               1 |                       0 |
| late_delivery         |                1 |              0 |              28 |                 0 |               1 |                       0 |
| payment_failure       |                0 |              0 |               0 |                30 |               0 |                       0 |
| refund_status         |                1 |              0 |               0 |                 0 |              28 |                       1 |
| wrong_or_missing_item |                0 |              0 |               1 |                 0 |               0 |                      29 |

The trained PyTorch weights and class names were saved in
`models/ticket_mlp_v1.pt`.

## 6. Model comparison

| Metric | TF-IDF + Logistic Regression | Sentence Embeddings + MLP |
|---|---:|---:|
| Accuracy | 0.9500 | **0.9556** |
| Macro-F1 | 0.9498 | **0.9556** |

The MLP achieved a slightly higher macro-F1 score than Logistic Regression.
Its macro-F1 improvement was 0.0058.

### Misclassified tickets and error analysis

The following eight distinct tickets were misclassified by the MLP.
The likely causes are interpretations based on their ticket text.

| ticket_id   | ticket_text                                                                                                                                                  | true_category         | predicted_category    | Likely cause                                                                    |
|:------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------|:----------------------|:--------------------------------------------------------------------------------|
| T0661       | food quality was terrible, soggy and undercooked, also unable to update my delivery address in the application, kindly resolve                               | food_quality          | app_or_account        | Food-quality wording may overlap with other complaint language.                 |
| T0010       | My order is very late, it was supposed to arrive 54 minutes ago, also where is my refund!!! https://help.example.com/t/4665                                  | late_delivery         | refund_status         | Late delivery may be associated with refund or compensation wording.            |
| T0596       | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!!                    | refund_status         | wrong_or_missing_item | Cancellation and missing-money language may overlap with missing-item patterns. |
| T0514       | cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice | refund_status         | app_or_account        | Cancellation wording may overlap with app or account issues.                    |
| T0177       | MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice   | wrong_or_missing_item | late_delivery         | Missing package/item wording may overlap with delivery-related language.        |
| T0646       | The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!!                  | food_quality          | refund_status         | Cold or stale food complaint may be associated with refund requests.            |
| T0091       | the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank                           | late_delivery         | app_or_account        | Delivery-partner and tracking language may overlap with app-related tickets.    |
| T0756       | unable to update my delivery address in the application, also the wallet payment did not go through yet money is gone order #ORD001761                       | app_or_account        | payment_failure       | Updating an address in the app may overlap with transaction-related language.   |

## 7. Final model selection

The sentence-embedding MLP was selected for subsequent Parts E and F
because it achieved the higher macro-F1 score of 0.9556, compared with
0.9498 for TF-IDF and Logistic Regression.

The selected model is saved as `models/ticket_mlp_v1.pt`.

The `classify_ticket(text)` function was implemented in `src/text.py`.
It returns the predicted category and its confidence score.

### Required prediction test

Input:

`my order has not arrived and it is late`

Predicted category: **late_delivery**

Confidence: **0.9124**

The required prediction test passed.


## Final integration summary

The sentence-embedding MLP was selected as the final ticket classifier with a macro-F1 score of 0.9556. The model is saved at `models/ticket_mlp_v1.pt` and exposed through `classify_ticket(text)` in `src/text.py`.

The classifier is integrated into the care workflow through the triage functionality. The required late-delivery prediction test returned the expected category with a confidence score of 0.9124.
