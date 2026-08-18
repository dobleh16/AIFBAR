"""Tool: escalar_a_humano — mark conversation as escalated."""
from __future__ import annotations

import uuid
from datetime import datetime

from app.agent.schemas import EscalarAHumanoInput, EscalarAHumanoOutput
from app.db.repositories.conversation_repo import ConversationRepository


async def escalar_a_humano(
    data: EscalarAHumanoInput,
    conversation_repo: ConversationRepository,
) -> EscalarAHumanoOutput:
    escalation_id = str(uuid.uuid4())

    await conversation_repo.update_status(
        restaurant_id=data.restaurant_id,
        conversation_id=data.conversation_id,
        status="escalated",
        extra_fields={
            "escalated_at": datetime.utcnow().isoformat(),
            "escalation_reason": data.reason,
            "escalation_summary": data.context_summary,
            "escalation_id": escalation_id,
        },
    )

    messages: dict[str, str] = {
        "user_request": (
            "Of course! Connecting you with a team member now. "
            "They'll be with you shortly 👤"
        ),
        "frustration_detected": (
            "I'm sorry for the inconvenience. Let me connect you with a team member "
            "who can help you right away 🙏"
        ),
        "ambiguity": (
            "I want to make sure I get this right — let me bring in a team member "
            "to assist you better."
        ),
        "payment_issue": (
            "I'm forwarding you to our team to handle your payment question. "
            "They'll be with you soon."
        ),
        "other": (
            "Connecting you with a team member now. Please hold on for a moment 👤"
        ),
    }

    return EscalarAHumanoOutput(
        escalated=True,
        escalation_id=escalation_id,
        message_to_customer=messages.get(data.reason, messages["other"]),
        estimated_wait_min=5,
    )


# ── Claude tool definition ─────────────────────────────────────────────────────
TOOL_DEFINITION = {
    "name": "escalar_a_humano",
    "description": (
        "Escalate the conversation to a human team member. Call this when: "
        "(1) the customer explicitly asks for a person, "
        "(2) you detect clear frustration, "
        "(3) the request is ambiguous and you cannot resolve it, or "
        "(4) there is a payment or sensitive issue."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "restaurant_id": {"type": "string"},
            "conversation_id": {"type": "string"},
            "reason": {
                "type": "string",
                "enum": [
                    "user_request",
                    "frustration_detected",
                    "ambiguity",
                    "payment_issue",
                    "other",
                ],
            },
            "context_summary": {
                "type": "string",
                "description": "1-2 sentence summary of the situation for the human agent.",
            },
        },
        "required": ["restaurant_id", "conversation_id", "reason", "context_summary"],
    },
}
