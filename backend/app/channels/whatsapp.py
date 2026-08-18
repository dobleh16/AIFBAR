"""
WhatsApp Business Cloud API channel implementation.

Handles:
- HMAC-SHA256 webhook signature validation
- Webhook payload parsing (text messages only, for now)
- Sending text messages via the Graph API
"""
from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any

import httpx
import structlog

from app.channels.base import IncomingMessage, MessagingChannel
from app.config import get_settings

logger = structlog.get_logger(__name__)

GRAPH_API_BASE = "https://graph.facebook.com/v19.0"


class WhatsAppChannel(MessagingChannel):
    def __init__(self) -> None:
        self._settings = get_settings()

    # ── Signature Validation ───────────────────────────────────────────────────

    def verify_signature(self, payload_bytes: bytes, signature_header: str) -> bool:
        """
        Meta signs the webhook payload with HMAC-SHA256 using the App Secret.
        Header format: "sha256=<hex_digest>"
        """
        if not signature_header.startswith("sha256="):
            return False
        expected = signature_header[len("sha256="):]
        computed = hmac.new(
            self._settings.whatsapp_app_secret.encode(),
            msg=payload_bytes,
            digestmod=hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(computed, expected)

    # ── Webhook Parsing ────────────────────────────────────────────────────────

    def parse_webhook(self, payload: dict[str, Any]) -> list[IncomingMessage]:
        """Extract text messages from a WhatsApp Cloud API webhook payload."""
        messages: list[IncomingMessage] = []

        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                phone_number_id = value.get("metadata", {}).get("phone_number_id", "")

                # Contacts info (name lookup)
                contacts = {
                    c["wa_id"]: c.get("profile", {}).get("name")
                    for c in value.get("contacts", [])
                }

                for msg in value.get("messages", []):
                    msg_type = msg.get("type")
                    if msg_type != "text":
                        # Skip non-text messages (images, audio, etc.) for now
                        logger.info(
                            "whatsapp_non_text_message",
                            msg_type=msg_type,
                            from_=msg.get("from"),
                        )
                        continue

                    from_phone = msg["from"]  # E.164 format
                    text = msg.get("text", {}).get("body", "").strip()

                    if not text:
                        continue

                    messages.append(
                        IncomingMessage(
                            channel="whatsapp",
                            restaurant_phone_id=phone_number_id,
                            customer_phone=from_phone,
                            customer_name=contacts.get(from_phone),
                            text=text,
                            raw=msg,
                        )
                    )

        return messages

    # ── Sending Messages ───────────────────────────────────────────────────────

    async def send_message(
        self, phone: str, text: str, phone_number_id: str, token: str | None = None
    ) -> None:
        """
        Send a text message via the WhatsApp Cloud API.

        Args:
            phone: Recipient E.164 phone number.
            text: Message body.
            phone_number_id: The Meta Business phone number ID.
            token: Per-restaurant WhatsApp token (overrides global if provided).
        """
        access_token = token or self._settings.whatsapp_app_secret
        url = f"{GRAPH_API_BASE}/{phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone,
            "type": "text",
            "text": {"body": text},
        }
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json=payload, headers=headers)

        if resp.status_code not in (200, 201):
            logger.error(
                "whatsapp_send_failed",
                status=resp.status_code,
                body=resp.text,
                to=phone,
            )
            resp.raise_for_status()

        logger.info("whatsapp_message_sent", to=phone, preview=text[:60])


# Singleton instance
whatsapp_channel = WhatsAppChannel()
