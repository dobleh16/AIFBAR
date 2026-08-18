"""Pydantic v2 domain models — Conversations."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.models.order import DeliveryType, OrderExtra

ConversationStatus = Literal["active", "escalated", "closed"]
MessageRole = Literal["user", "assistant", "tool"]


class Message(BaseModel):
    role: MessageRole
    content: str
    tool_name: str | None = None
    tool_use_id: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class OrderDraftItem(BaseModel):
    item_id: str
    name: str
    quantity: int
    unit_price: int  # cents
    extras: list[OrderExtra] = Field(default_factory=list)


class OrderDraft(BaseModel):
    """Partial order being assembled during conversation."""
    items: list[OrderDraftItem] = Field(default_factory=list)
    delivery_type: DeliveryType | None = None
    delivery_address: str | None = None
    delivery_zone_id: str | None = None


class Conversation(BaseModel):
    id: str                         # = customer_phone (one active conv per customer)
    restaurant_id: str
    customer_phone: str
    customer_name: str | None = None
    language: Literal["es", "en"] = "es"
    status: ConversationStatus = "active"
    current_order_draft: OrderDraft | None = None
    messages: list[Message] = Field(default_factory=list)  # last 50
    last_message_at: datetime | None = None
    escalated_at: datetime | None = None
    closed_at: datetime | None = None


class ConversationCreate(BaseModel):
    customer_phone: str
    restaurant_id: str
    customer_name: str | None = None
    language: Literal["es", "en"] = "es"
