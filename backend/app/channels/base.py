"""Abstract base class for messaging channels."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class IncomingMessage:
    """Normalised inbound message regardless of channel."""
    channel: str            # "whatsapp" | "twilio" | etc.
    restaurant_phone_id: str  # identifies which restaurant received the msg
    customer_phone: str     # sender's phone number (E.164 format)
    customer_name: str | None
    text: str
    raw: dict[str, Any]     # original webhook payload for audit


class MessagingChannel(ABC):
    """All messaging integrations must implement this interface."""

    @abstractmethod
    def parse_webhook(self, payload: dict[str, Any]) -> list[IncomingMessage]:
        """
        Parse a raw webhook payload and return zero or more normalised messages.
        Returns [] for non-message events (e.g. delivery receipts).
        """
        ...

    @abstractmethod
    async def send_message(self, phone: str, text: str, phone_number_id: str) -> None:
        """Send a text message to the customer."""
        ...

    @abstractmethod
    def verify_signature(self, payload_bytes: bytes, signature_header: str) -> bool:
        """Return True if the webhook signature is valid."""
        ...
