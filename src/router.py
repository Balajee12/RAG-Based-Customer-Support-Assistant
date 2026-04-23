ESCALATION_KEYWORDS = [
    "human", "agent", "representative", "escalate",
    "complaint", "urgent", "frustrated", "angry", "lawsuit",
    "refund", "cancel", "speak to someone",
]

GREETING_KEYWORDS = ["hello", "hi", "hey", "good morning", "good evening", "howdy"]


def detect_intent(query: str) -> str:
    """
    Returns one of: 'escalate' | 'greeting' | 'rag'
    """
    q = query.lower().strip()

    if any(kw in q for kw in ESCALATION_KEYWORDS):
        return "escalate"

    if any(kw in q for kw in GREETING_KEYWORDS):
        return "greeting"

    return "rag"


def route(state: dict) -> str:
    """
    LangGraph conditional edge function.
    Returns the next node name based on intent.
    """
    return state.get("intent", "rag")
