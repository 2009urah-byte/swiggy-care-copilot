
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy
)
from memory import Memory
from text import classify_ticket
from llm import build_prompt, mock_llm


def _is_memory_question(message):
    q = message.lower()
    return any(term in q for term in [
        "my name", "which order", "what did i ask earlier",
        "remind me", "what was my order", "changing my number",
        "change my number"
    ])


def _is_greeting(message):
    return message.strip().lower() in {
        "hi", "hello", "hey", "good morning", "good afternoon"
    }


def _policy_context(query):
    results = search_policy(query)
    import rag

    if not results or results[0]["score"] < rag.MIN_SCORE:
        return [{"source": "INSUFFICIENT",
                 "text": "No relevant policy context was retrieved."}], results

    return [
        {
            "source": item.get("source", item.get("chunk_id", "INSUFFICIENT")),
            "text": item["text"]
        }
        for item in results
    ], results


def run_agent(message, session):
    """Run one customer-care turn and return answer plus an auditable trace."""
    trace = []
    message = message if isinstance(message, str) else ""

    # Validate empty input before calling any tool.
    if not message.strip():
        return {
            "answer": "Please enter a message so I can help you.",
            "trace": trace
        }

    # Perceive.
    session.add_user(message)
    ids = re.findall(r"\bORD\d+\b", message.upper())
    order_id = ids[0] if ids else None

    try:
        category, confidence = classify_ticket(message)
    except Exception:
        category, confidence = "unknown", 0.0

    # Validate any order reference before taking action.
    if order_id and not re.fullmatch(r"ORD\d{6}", order_id):
        answer = (
            "Sorry, that order ID does not look valid. "
            "Please share an ID in the format ORD followed by six digits."
        )
        session.add_ai(answer)
        return {"answer": answer, "trace": trace}

    # Memory questions are answered from key facts or vector recall.
    if _is_memory_question(message):
        q = message.lower()

        if "earlier" in q or "changing my number" in q or "change my number" in q:
            recalled = session.recall(message, k=2)
            if recalled:
                best = recalled[0]
                content = (
                    f'In turn {best["turn_number"]}, you asked: '
                    f'"{best["text"]}" '
                    f'(similarity score: {best["score"]:.4f}).'
                )
                chunks = [{"source": "MEMORY", "text": content}]
            else:
                chunks = [{"source": "INSUFFICIENT",
                           "text": "No matching earlier turn was found."}]
        else:
            facts = session.key_facts
            name = facts.get("name", "not available")
            last_order = facts.get("last_order_id", "not available")
            city = facts.get("city", "not available")
            content = (
                f'Your name is {name}. The order you mentioned was '
                f'{last_order}. Your city is {city}.'
            )
            chunks = [{"source": "MEMORY", "text": content}]

        history = [
            f'{x["role"]}: {x["text"]}'
            for x in session.history_for_prompt()
        ]
        prompt = build_prompt(message, chunks, history)
        answer = mock_llm(prompt)
        session.add_ai(answer)
        return {"answer": answer, "trace": trace}

    if _is_greeting(message):
        answer = "Hi! I’m Swiggy Care Copilot. How can I help with your order today?"
        session.add_ai(answer)
        return {"answer": answer, "trace": trace}

    # Reason and act.
    # Any valid order ID triggers order details and P01 compensation checks.
    # A missing order is checked once and stops further order-related actions.
    remembered_id = session.key_facts.get("last_order_id")
    q = message.lower()

    if not order_id and remembered_id and any(
        word in q for word in ["late", "delay", "compensation", "credit"]
    ):
        order_id = remembered_id

    chunks = []
    tool_context = []

    if order_id:
        thought = (
            f"An order reference {order_id} is present or remembered. "
            "Validate the order first, then check delay compensation."
        )

        details = get_order_details(order_id)
        trace.append({
            "thought": thought,
            "action": "get_order_details",
            "action_input": {"order_id": order_id},
            "observation": details
        })

        if "error" in details:
            answer = (
                "Sorry, I couldn't find that order. Please check the order ID "
                "and share the correct six-digit reference."
            )
            session.add_ai(answer)
            return {"answer": answer, "trace": trace}

        compensation = check_delay_compensation(order_id)
        trace.append({
            "thought": "The order exists. Apply the documented P01 delay thresholds.",
            "action": "check_delay_compensation",
            "action_input": {"order_id": order_id},
            "observation": compensation
        })

        risk = predict_refund_risk(order_id)
        trace.append({
            "thought": "Estimate refund risk using the trained Part B model.",
            "action": "predict_refund_risk",
            "action_input": {"order_id": order_id},
            "observation": risk
        })

        content = (
            f'Order {order_id} was delivered in {details["actual_delivery_min"]:.0f} '
            f'minutes against a promised {details["promised_delivery_min"]:.0f} '
            f'minutes, a delay of {details["delay_min"]:.0f} minutes. '
            f'P01 compensation is INR {compensation["compensation_inr"]}. '
            f'Refund risk probability is {risk.get("refund_risk_probability", 0):.3f}; '
            f'high risk: {risk.get("high_refund_risk", False)}.'
        )
        chunks = [{"source": "P01", "text": content}]

    else:
        thought = (
            f"Ticket category predicted as {category} "
            f"(confidence {confidence:.3f}). No order ID is present. "
            "Search the policy handbook for a grounded answer."
        )
        results = search_policy(message)
        trace.append({
            "thought": thought,
            "action": "search_policy",
            "action_input": {"query": message},
            "observation": results
        })

        import rag
        if results and results[0]["score"] >= rag.MIN_SCORE:
            chunks = [
                {
                    "source": x.get("source", x.get("chunk_id", "INSUFFICIENT")),
                    "text": x["text"]
                }
                for x in results
            ]
        else:
            chunks = [{
                "source": "INSUFFICIENT",
                "text": "No sufficiently relevant policy was found."
            }]

    history = [
        f'{x["role"]}: {x["text"]}'
        for x in session.history_for_prompt()
    ]
    prompt = build_prompt(message, chunks, history)
    answer = mock_llm(prompt)

    session.add_ai(answer)
    return {"answer": answer, "trace": trace}
