import re

def build_prompt(query, chunks, history=None):
    """Build a grounded prompt with the five required sections."""

    context_lines = []
    for chunk in chunks or []:
        source = chunk.get("source", chunk.get("policy_id", "INSUFFICIENT"))
        text = chunk.get("text", "")
        context_lines.append(f"[{source}] {text}")

    context = "\n".join(context_lines) if context_lines else "[INSUFFICIENT] No relevant policy."

    history_text = "\n".join(str(item) for item in (history or []))
    if not history_text:
        history_text = "No previous conversation."

    return f"""Goal:
Answer the customer's question using only the supplied policy context and conversation history.

Context:
{context}

Conversation history:
{history_text}

Constraint:
- Answer only from the supplied context.
- Cite the source policy ID or [MEMORY].
- If the context is insufficient, respond exactly: No policy found for this question.
- Keep the answer under 80 words.
- Never invent policy details.

Format:
Provide a concise answer followed by its source tag in square brackets.

Example:
Question: What happens if my delivery is delayed?
Context: [P01] Delays of at least 60 minutes qualify for INR 100 wallet credit.
Answer: A delay of at least 60 minutes qualifies for INR 100 wallet credit. [P01]

Question: What is the capital of Australia?
Context: [INSUFFICIENT] No relevant policy.
Answer: No policy found for this question.

Customer question:
{query}
"""


def mock_llm(prompt):
    """Deterministic response using only the first context chunk."""

    match = re.search(
        r"(?ms)^Context:\s*\n(.*?)(?=^Conversation history:|^Constraint:)",
        prompt
    )

    if not match:
        return "No policy found for this question."

    context = match.group(1).strip()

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
