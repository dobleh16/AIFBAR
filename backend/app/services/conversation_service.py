"""
Conversation service — manages the full lifecycle of a conversation:
load context → run agent → persist messages → send reply.
"""
from __future__ import annotations

from datetime import datetime

import structlog

from app.agent.agent import AgentOrchestrator
from app.channels.whatsapp import whatsapp_channel
from app.db.firestore import get_db
from app.db.repositories.conversation_repo import ConversationRepository
from app.db.repositories.restaurant_repo import RestaurantRepository
from app.models.conversation import Message

logger = structlog.get_logger(__name__)


async def process_incoming_message(
    restaurant_id: str,
    customer_phone: str,
    customer_name: str | None,
    user_text: str,
    phone_number_id: str,
    whatsapp_token: str,
) -> None:
    """
    Full pipeline for one inbound message:
    1. Load/create conversation from Firestore
    2. Detect language (simple heuristic)
    3. Run the agent
    4. Persist both the user message and the agent response
    5. Send the reply via WhatsApp
    """
    db = get_db()
    conv_repo = ConversationRepository(db)
    restaurant_repo = RestaurantRepository(db)
    agent = AgentOrchestrator()

    log = logger.bind(
        restaurant_id=restaurant_id,
        customer_phone=customer_phone,
    )

    # Load conversation (creates if first contact)
    conversation = await conv_repo.get_or_create(restaurant_id, customer_phone)

    # Update customer name if we just learned it
    if customer_name and not conversation.customer_name:
        await conv_repo.update_status(
            restaurant_id, conversation.id, conversation.status,
            extra_fields={"customer_name": customer_name},
        )
        conversation.customer_name = customer_name

    # Simple language detection — if message contains mostly non-ASCII → assume Spanish
    # Claude will naturally respond in the right language from the system prompt rules.
    detected_lang = _detect_language(user_text)
    if detected_lang != conversation.language:
        await conv_repo.update_status(
            restaurant_id, conversation.id, conversation.status,
            extra_fields={"language": detected_lang},
        )
        conversation.language = detected_lang

    # Load restaurant config for fallback message
    restaurant = await restaurant_repo.get(restaurant_id)
    fallback = restaurant.fallback_message if restaurant else (
        "Lo sentimos, estamos teniendo problemas técnicos. Por favor intenta de nuevo."
    )

    log.info("processing_message", text_preview=user_text[:60])

    # Run agent
    agent_response = await agent.run(conversation, user_text, fallback)

    # Persist messages
    now = datetime.utcnow()
    new_messages = [
        Message(role="user", content=user_text, timestamp=now),
        Message(role="assistant", content=agent_response, timestamp=now),
    ]
    await conv_repo.save_messages(restaurant_id, conversation.id, new_messages)

    # Send reply via WhatsApp
    await whatsapp_channel.send_message(
        phone=customer_phone,
        text=agent_response,
        phone_number_id=phone_number_id,
        token=whatsapp_token,
    )

    log.info("message_processed", response_preview=agent_response[:60])


def _detect_language(text: str) -> str:
    """
    Heuristic: count accented characters and Spanish-specific words.
    Returns 'es' or 'en'.
    """
    spanish_indicators = set("áéíóúüñ¿¡")
    spanish_words = {"hola", "quiero", "menú", "pedido", "domicilio", "por", "favor"}
    text_lower = text.lower()
    has_accents = any(c in spanish_indicators for c in text_lower)
    has_spanish_words = any(w in text_lower.split() for w in spanish_words)
    return "es" if (has_accents or has_spanish_words) else "en"
