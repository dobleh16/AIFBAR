"""
WhatsApp webhook endpoint.

GET  /api/v1/webhook/whatsapp  — Meta verification challenge
POST /api/v1/webhook/whatsapp  — Incoming messages

Security:
- GET: verify_token check (handshake with Meta)
- POST: HMAC-SHA256 signature validation before any processing
"""
from __future__ import annotations

import structlog
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, Response

from app.channels.whatsapp import whatsapp_channel
from app.config import get_settings
from app.db.firestore import get_db
from app.db.repositories.restaurant_repo import RestaurantRepository
from app.services.conversation_service import process_incoming_message

router = APIRouter()
logger = structlog.get_logger(__name__)


@router.get("/whatsapp")
async def whatsapp_verify(request: Request) -> Response:
    """
    Meta calls this endpoint to verify the webhook URL.
    Must respond with hub.challenge if hub.verify_token matches.
    """
    settings = get_settings()
    params = request.query_params

    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == settings.whatsapp_verify_token:
        logger.info("webhook_verified")
        return Response(content=challenge, media_type="text/plain")

    logger.warning("webhook_verification_failed", mode=mode, token=token)
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/whatsapp")
async def whatsapp_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
) -> dict:
    """
    Receive inbound WhatsApp messages.

    Returns 200 immediately (Meta requires < 15s response).
    Message processing runs as a background task.
    """
    # 1. Read raw body for signature validation
    body_bytes = await request.body()
    signature = request.headers.get("x-hub-signature-256", "")

    # 2. Validate HMAC signature
    if not whatsapp_channel.verify_signature(body_bytes, signature):
        logger.warning("invalid_webhook_signature")
        raise HTTPException(status_code=403, detail="Invalid signature")

    # 3. Parse payload
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    # 4. Parse into normalised messages
    messages = whatsapp_channel.parse_webhook(payload)
    if not messages:
        # Delivery receipts, status updates, etc. — acknowledge and ignore
        return {"status": "ok"}

    # 5. Resolve restaurant_id from phone_number_id
    db = get_db()
    restaurant_repo = RestaurantRepository(db)

    for msg in messages:
        restaurant_id = await _resolve_restaurant_id(
            msg.restaurant_phone_id, restaurant_repo
        )
        if not restaurant_id:
            logger.warning(
                "unknown_phone_number_id",
                phone_number_id=msg.restaurant_phone_id,
            )
            continue

        # Load restaurant token for reply
        restaurant = await restaurant_repo.get(restaurant_id)
        if not restaurant:
            continue

        whatsapp_token = restaurant.whatsapp_token

        # 6. Enqueue processing as background task (non-blocking)
        background_tasks.add_task(
            process_incoming_message,
            restaurant_id=restaurant_id,
            customer_phone=msg.customer_phone,
            customer_name=msg.customer_name,
            user_text=msg.text,
            phone_number_id=msg.restaurant_phone_id,
            whatsapp_token=whatsapp_token,
        )

    return {"status": "ok"}


async def _resolve_restaurant_id(
    phone_number_id: str,
    restaurant_repo: RestaurantRepository,
) -> str | None:
    """
    Look up the restaurant that owns this WhatsApp phone number ID.
    In a multi-tenant setup we query Firestore for the match.
    """
    # TODO: add a top-level index collection `phone_number_index/{phone_id} → restaurant_id`
    # for O(1) lookup instead of collection scan.  For MVP a small scan is acceptable.
    db = restaurant_repo._db
    query = (
        db.collection("restaurants")
        .where("whatsapp_phone_id", "==", phone_number_id)
        .limit(1)
    )
    async for doc in query.stream():
        return doc.id
    return None
