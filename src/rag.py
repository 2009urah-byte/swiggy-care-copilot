
import re
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(".")
POLICY_PATH = ROOT / "data/raw/policies.md"
STORE_PATH = ROOT / "data/processed/policy_store.json"

MODEL_NAME = "all-MiniLM-L6-v2"
MIN_SCORE = 0.20717820494061434

model = SentenceTransformer(MODEL_NAME)


# 1. SECTION CHUNKING

def section_chunker(text):
    pattern = r"(?m)^##\s+(P\d{2})\s*-\s*"
    matches = list(re.finditer(pattern, text))

    chunks = []

    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        chunks.append({
            "chunk_id": match.group(1),
            "source": match.group(1),
            "text": text[match.start():end].strip()
        })

    return chunks


# 2. FIXED-SIZE CHUNKING

def fixed_size_chunker(text, size=200):
    return [
        {
            "chunk_id": f"FIXED_{i:03d}",
            "source": f"FIXED_{i:03d}",
            "text": text[i:i + size]
        }
        for i in range(0, len(text), size)
    ]


# 3. EMBEDDINGS

def embed_texts(texts):
    embeddings = model.encode(
        list(texts),
        convert_to_numpy=True,
        show_progress_bar=False
    )

    assert embeddings.shape[1] == 384

    return embeddings


# 4. COSINE SIMILARITY

def cosine_sim(a, b):
    a = np.asarray(a)
    b = np.asarray(b)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)


# 5. VERIFY COSINE IMPLEMENTATION

def verify_cosine(embeddings):
    differences = []

    for i in range(20):
        a = embeddings[i]
        b = embeddings[i + 1]

        own = cosine_sim(a, b)

        sklearn_score = cosine_similarity(
            a.reshape(1, -1),
            b.reshape(1, -1)
        )[0][0]

        differences.append(abs(own - sklearn_score))

    maximum_difference = max(differences)

    assert maximum_difference < 1e-6

    return maximum_difference


# 6. SAVE VECTOR STORE

def build_store(chunks):
    embeddings = embed_texts([c["text"] for c in chunks])

    store = []

    for chunk, vector in zip(chunks, embeddings):
        store.append({
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "text": chunk["text"],
            "vector": vector.tolist()
        })

    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)

    return store


# 7. RETRIEVAL

def retrieve(query, k=3, store=None):
    if store is None:
        with open(STORE_PATH, encoding="utf-8") as f:
            store = json.load(f)

    query_vector = embed_texts([query])[0]

    results = []

    for item in store:
        score = cosine_sim(
            query_vector,
            item["vector"]
        )

        results.append({
            "chunk_id": item["chunk_id"],
            "source": item["source"],
            "text": item["text"],
            "score": score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:k]


# 8. KEYWORD BASELINE

def keyword_retrieve(query, chunks, k=3):
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

    query_words = set(re.findall(r"\b[a-z]+\b", query.lower()))
    query_words -= ENGLISH_STOP_WORDS

    results = []

    for chunk in chunks:
        chunk_words = set(
            re.findall(r"\b[a-z]+\b", chunk["text"].lower())
        )

        chunk_words -= ENGLISH_STOP_WORDS

        score = len(query_words & chunk_words)

        results.append({
            **chunk,
            "score": score
        })

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )[:k]


# 9. EVALUATION QUESTIONS

QUESTIONS = [
    ("My food reached after an hour, do I get anything for the wait?", "P01"),
    ("How long until the money is back in my bank account after cancelling?", "P02"),
    ("They forgot to include my raita", "P03"),
    ("The biryani was stone cold and soggy when it arrived", "P04"),
    ("Amount debited from my UPI but the order did not go through", "P05"),
    ("Can I pay by cash for a 3000 rupee order?", "P06"),
    ("I changed my mind right after placing the order, any charge?", "P07"),
    ("Can I use two coupons together?", "P08"),
    ("I got a new SIM and need to update my registered number", "P09"),
    ("The app freezes whenever I open the cart", "P10"),
    ("Do Gold members pay delivery fee on small orders?", "P11"),
    ("Nobody solved my issue for three days, who do I talk to?", "P12")
]


def evaluate_method(method, chunks):
    hits = {1: 0, 3: 0}
    rows = []

    for question, expected in QUESTIONS:
        results = method(question, chunks, 3)

        if results:
            top1 = results[0]["source"]
            score = results[0]["score"]
        else:
            top1 = "NONE"
            score = 0

        if method == retrieve:
            # Section store: policy ID is the source.
            relevant = lambda x: x["source"] == expected
        elif method == keyword_retrieve:
            relevant = lambda x: x["source"] == expected
        else:
            relevant = lambda x: x["source"] == expected

        # For fixed-size chunks, count any chunk overlapping
        # the correct policy section as a hit.
        if chunks and chunks[0]["source"].startswith("FIXED"):
            policy = next(
                c["text"] for c in section_chunks
                if c["source"] == expected
            )
            relevant = lambda x: (
                x["text"] in policy or policy in x["text"]
                or x["text"] in [
                    c["text"] for c in fixed_chunks
                    if c["text"] in policy
                ]
            )

        for k in (1, 3):
            hits[k] += int(any(relevant(x) for x in results[:k]))

        rows.append({
            "question": question,
            "expected": expected,
            "top1": top1,
            "score": score
        })

    return hits, rows


# 10. GROUNDED PROMPT AND MOCK LLM

def build_prompt(query, chunks, history=None):
    context = "\n".join(
        f"[{c['source']}] {c['text']}"
        for c in chunks
    )

    history_text = str(history or [])

    return f"""
Goal:
Answer the customer's question using the policy handbook.

Context:
{context}

Conversation history:
{history_text}

Constraint:
Use ONLY the supplied context.
Never invent policy rules.
Cite the source policy ID.
If the context is insufficient, refuse.
Keep the answer under 80 words.

Format:
A concise answer followed by its source citation.

Example 1:
Question: How long does a UPI refund take?
Context: [P02] UPI refunds take 2 to 3 business days.
Answer: UPI refunds take 2 to 3 business days. [P02]

Example 2:
Question: What is the capital of Australia?
Context: [INSUFFICIENT] No relevant policy.
Answer: No policy found for this question.
"""


def mock_llm(prompt):
    """Generate a deterministic answer using only the first context chunk."""

    context_match = re.search(
        r"(?ms)^Context:\s*\n(.*?)(?=^Conversation history:|^Constraint:)",
        prompt
    )

    if not context_match:
        return "No policy found for this question."

    context = context_match.group(1).strip()

    if not context or "[INSUFFICIENT]" in context:
        return "No policy found for this question."

    chunks = re.findall(
        r"(?ms)^\[(P\d{2}|MEMORY)\]\s*(.*?)(?=^\[(?:P\d{2}|MEMORY)\]|\Z)",
        context
    )

    if not chunks:
        return "No policy found for this question."

    source, content = chunks[0]
    content = " ".join(content.split())

    return f"{content} [{source}]"
def answer(query):
    results = retrieve(query, k=3)

    if not results or results[0]["score"] < MIN_SCORE:
        prompt = build_prompt(
            query,
            [{"source": "INSUFFICIENT", "text": "No relevant policy."}]
        )
        return {
            "answer": mock_llm(prompt),
            "score": results[0]["score"] if results else 0,
            "sources": []
        }

    prompt = build_prompt(query, results)

    return {
        "answer": mock_llm(prompt),
        "score": results[0]["score"],
        "sources": [x["source"] for x in results]
    }
