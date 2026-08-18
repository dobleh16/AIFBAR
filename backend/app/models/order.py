"""Pydantic v2 domain models — Orders."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

OrderStatus = Literal[
    "received", "preparing", "on_the_way", "ready", "delivered", "cancelled"
]

DeliveryType = Literal["pickup", "delivery"]

StatusChangedBy = Literal["agent", "human"]


class OrderExtra(BaseModel):
    name: str
    price: int  # cents


class OrderItem(BaseModel):
    item_id: str
    name: str
    quantity: int
    unit_price: int  # cents
    extras: list[OrderExtra] = Field(default_factory=list)
    subtotal: int  # cents — computed: (unit_price + sum(extras)) * quantity


class StatusHistoryEntry(BaseModel):
    status: OrderStatus
    changed_at: datetime
    changed_by: StatusChangedBy


class Order(BaseModel):
    id: str
    restaurant_id: str
    conversation_id: str
    customer_phone: str
    customer_name: str | None = None
    items: list[OrderItem]
    delivery_type: DeliveryType
    delivery_address: str | None = None
    delivery_zone_id: str | None = None
    delivery_fee: int = 0   # cents
    subtotal: int = 0       # cents (items only)
    total: int = 0          # cents (subtotal + delivery_fee)
    status: OrderStatus = "received"
    status_history: list[StatusHistoryEntry] = Field(default_factory=list)
    notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class OrderCreate(BaseModel):
    conversation_id: str
    customer_phone: str
    customer_name: str | None = None
    items: list[OrderItem]
    delivery_type: DeliveryType
    delivery_address: str | None = None
    delivery_zone_id: str | None = None
    delivery_fee: int = 0
    notes: str | None = None


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    changed_by: StatusChangedBy = "human"

    def to_update_dict(self) -> dict[str, Any]:
        return {"status": self.status}
