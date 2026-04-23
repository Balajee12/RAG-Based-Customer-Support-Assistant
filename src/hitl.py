import datetime

ESCALATION_LOG = []


def escalate(query: str) -> str:
    """
    Simulates HITL escalation.
    In production this would notify a human agent via email/ticket/Slack.
    Returns a holding message to the user.
    """
    ticket = {
        "id": f"TICKET-{len(ESCALATION_LOG) + 1:04d}",
        "query": query,
        "timestamp": datetime.datetime.now().isoformat(),
        "status": "pending_human_review",
    }
    ESCALATION_LOG.append(ticket)

    _log_ticket(ticket)

    return (
        f"Your request has been escalated to a human agent.\n"
        f"Ticket ID: {ticket['id']}\n"
        f"A representative will respond shortly. Thank you for your patience."
    )


def get_human_response(ticket_id: str, human_reply: str) -> str:
    """
    Integrates a human agent's response back into the system.
    """
    for ticket in ESCALATION_LOG:
        if ticket["id"] == ticket_id:
            ticket["status"] = "resolved"
            ticket["human_response"] = human_reply
            return f"[Agent Response] {human_reply}"
    return "Ticket not found."


def _log_ticket(ticket: dict) -> None:
    with open("escalation_log.txt", "a") as f:
        f.write(f"{ticket['timestamp']} | {ticket['id']} | {ticket['query']}\n")
