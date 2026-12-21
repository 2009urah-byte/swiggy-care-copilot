
import re
import numpy as np

MAX_CONTEXT_TOKENS = 150


class Memory:
    """Conversation buffer, key facts and embedding-based turn memory."""

    def __init__(self, embedding_model=None):
        if embedding_model is None:
            import rag
            embedding_model = rag.model

        self.embedding_model = embedding_model
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.turn_count = 0

    @staticmethod
    def token_count(text):
        return len(str(text).split())

    def add_user(self, text):
        self.turn_count += 1
        self.buffer.append({"role": "user", "text": text})
        self._update_facts(text)

        vector = self.embedding_model.encode(
            [text], convert_to_numpy=True
        )[0]

        self.vector_memory.append({
            "turn_number": self.turn_count,
            "text": text,
            "vector": np.asarray(vector, dtype=float)
        })

    def add_ai(self, text):
        self.buffer.append({"role": "AI", "text": text})

    def _update_facts(self, text):
        name = re.search(
            r"\b(?:I am|my name is)\s+([A-Za-z][A-Za-z'-]*)",
            text, flags=re.I
        )
        if name:
            self.key_facts["name"] = name.group(1).strip()

        city = re.search(r"\bfrom\s+([A-Za-z][A-Za-z .'-]*)", text, flags=re.I)
        if city:
            self.key_facts["city"] = city.group(1).strip().rstrip(".,!?")

        order = re.search(r"\bORD\d{6}\b", text, flags=re.I)
        if order:
            self.key_facts["last_order_id"] = order.group(0).upper()

    def history_for_prompt(self):
        """Return the newest complete messages that fit the token budget."""
        selected = []
        used = 0

        for item in reversed(self.buffer):
            line = f'{item["role"]}: {item["text"]}'
            count = self.token_count(line)

            if used + count > MAX_CONTEXT_TOKENS:
                break

            selected.append(item)
            used += count

        selected.reverse()
        return selected

    def buffer_stats(self):
        visible = self.history_for_prompt()
        visible_tokens = sum(
            self.token_count(f'{x["role"]}: {x["text"]}') for x in visible
        )
        return {
            "total_messages": len(self.buffer),
            "visible_messages": len(visible),
            "visible_tokens": visible_tokens,
            "older_turns_dropped": len(visible) < len(self.buffer)
        }

    def recall(self, query, k=2):
        """Return the k most similar stored user turns using cosine similarity."""
        if not self.vector_memory:
            return []

        import rag
        query_vector = self.embedding_model.encode(
            [query], convert_to_numpy=True
        )[0]

        scored = []
        for item in self.vector_memory:
            # Do not retrieve the current message as its own memory.
            if item["turn_number"] == self.turn_count:
                continue

            score = max(
                -1.0,
                min(1.0, float(rag.cosine_sim(query_vector, item["vector"])))
            )
            scored.append({
                "turn_number": item["turn_number"],
                "text": item["text"],
                "score": float(score)
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:k]
