
import re
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


lemmatizer = WordNetLemmatizer()


def clean_text(s):
    """
    Clean ticket text:
    1. Lowercase
    2. Remove URLs, mentions, hashtags and order references
    3. Remove punctuation and digits
    4. Tokenize into words
    """

    if not isinstance(s, str):
        return ""

    # 1. Convert to lowercase
    s = s.lower()

    # 2. Remove URLs
    s = re.sub(r'https?://\S+|www\.\S+', ' ', s)

    # Remove email addresses
    s = re.sub(r'\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b', ' ', s)

    # Remove user mentions
    s = re.sub(r'@\w+', ' ', s)

    # Remove hashtags, including their text
    s = re.sub(r'#\w+', ' ', s)

    # Remove order references
    s = re.sub(r'\border\s*(?:number|no\.?)?\s*[:#-]?\s*ord\d+\b',
               ' ', s)

    # 3. Remove punctuation and digits
    s = re.sub(r'[^a-z\s]', ' ', s)

    # 4. Tokenize into words
    tokens = s.split()

    return " ".join(tokens)


def preprocess(s):
    """
    Apply clean_text, remove stop words and lemmatize tokens.
    """

    cleaned = clean_text(s)
    tokens = cleaned.split()

    # Remove stop words
    tokens = [
        word for word in tokens
        if word not in ENGLISH_STOP_WORDS
    ]

    # Lemmatize words
    tokens = [
        lemmatizer.lemmatize(word)
        for word in tokens
    ]

    return " ".join(tokens)


import math
from collections import Counter

def tfidf_manual(corpus, doc_index, term):
    """
    Calculate TF-IDF manually.
    TF = count(term in document) / total words in document
    IDF = log(total documents / documents containing term)
    """
    term = term.lower().strip()
    documents = [doc.split() for doc in corpus]

    if doc_index < 0 or doc_index >= len(documents):
        raise IndexError("Invalid document index")

    document = documents[doc_index]

    if not document or term not in document:
        return 0.0

    term_count = document.count(term)
    tf = term_count / len(document)

    document_frequency = sum(
        1 for doc in documents if term in doc
    )

    idf = math.log(len(documents) / document_frequency)

    return tf * idf


# Load the selected PyTorch ticket classifier
def classify_ticket(text):
    import torch
    import torch.nn as nn
    from sentence_transformers import SentenceTransformer
    from pathlib import Path

    model_path = Path(__file__).resolve().parent.parent / "models" / "ticket_mlp_v1.pt"

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    checkpoint = torch.load(
        model_path,
        map_location=device,
        weights_only=False
    )

    class_names = checkpoint["class_names"]

    class TicketMLP(nn.Module):
        def __init__(self):
            super().__init__()
            self.network = nn.Sequential(
                nn.Linear(384, 128),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(128, len(class_names))
            )

        def forward(self, x):
            return self.network(x)

    model = TicketMLP().to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    # Use lightly cleaned text, not lemmatized text
    cleaned = clean_text(text)

    embedding = embedding_model.encode(
        [cleaned],
        convert_to_numpy=True
    )

    tensor = torch.tensor(
        embedding,
        dtype=torch.float32
    ).to(device)

    with torch.no_grad():
        logits = model(tensor)
        probabilities = torch.softmax(logits, dim=1)

    predicted_index = torch.argmax(probabilities, dim=1).item()

    category = class_names[predicted_index]
    confidence = probabilities[0, predicted_index].item()

    return category, float(confidence)
