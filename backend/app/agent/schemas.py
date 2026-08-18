"""Pydantic v2 schemas for the agent layer — tool inputs/outputs and agent state."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel


# ── Tool Inputs ────────────────────────────────────────────────────────────────

class ConsultarMenuInput(BaseModel):
    restaurant_id: str
    category_id: str | None = None
    only_available: bool = True


class OrderLineInput(BaseModel):
    item_id: str
    name: str
    unit_price_cents: int
    quantity: int
    extras: list[dict[str, Any]] = []   # [{name: str, price_cents: int}]


class CalcularTotalInput(BaseModel):
    items: list[OrderLineInput]
    delivery_type: Literal["pickup", "delivery"]
    delivery_fee_cents: int = 0
    min_order_amount_cents: int = 0


class CreateOrderItemInput(BaseModel):
    item_id: str
    name: str
    quantity: int
    unit_price_cents: int
    extras: list[dict[str, Any]] = []


class CrearPedidoInput(BaseModel):
    restaurant_id: str
    conversation_id: str
    customer_phone: str
    customer_name: str | None = None
    items: list[CreateOrderItemInput]
    delivery_type: Literal["pickup", "delivery"]
    delivery_address: str | None = None
    delivery_zone_id: str | None = None
    delivery_fee_cents: int = 0
    notes: str | None = None


class ConsultarEstadoPedidoInput(BaseModel):
    restaurant_id: str
    conversation_id: str
    order_id: str | None = None


class VerificarZonaDomicilioInput(BaseModel):
    restaurant_id: str
    address_text: str


class EscalarAHumanoInput(BaseModel):
    restaurant_id: str
    conversation_id: str
    reason: Literal[
        "user_request", "frustration_detected", "ambiguity", "payment_issue", "other"
    ]
    context_summary: str


# ── Tool Outputs ───────────────────────────────────────────────────────────────

class MenuItemOut(BaseModel):
    item_id: str
    name: str
    description: str
    price_cents: int
    category: str
    ingredients: list[str]
    extras: list[dict[str, Any]]
    is_available: bool


class ConsultarMenuOutput(BaseModel):
    items: list[MenuItemOut]
    categories: list[str]
    currency: str


class CalcularTotalOutput(BaseModel):
    items_subtotal_cents: int
    delivery_fee_cents: int
    total_cents: int
    meets_minimum: bool
    missing_for_minimum_cents: int
    formatted_summary: str


class CrearPedidoOutput(BaseModel):
    order_id: str
    status: str
    total_cents: int
    estimated_time_min: int | None
    confirmation_message: str


class ConsultarEstadoPedidoOutput(BaseModel):
    order_id: str
    status: str
    status_label: str
    items_summary: str
    total_cents: int
    delivery_type: str
    created_at: str
    status_message: str


class VerificarZonaDomicilioOutput(BaseModel):
    covered: bool
    zone_id: str | None
    zone_name: str | None
    delivery_fee_cents: int | None
    min_delivery_time_min: int | None
    max_delivery_time_min: int | None
    response_message: str


class EscalarAHumanoOutput(BaseModel):
    escalated: bool
    escalation_id: str
    message_to_customer: str
    estimated_wait_min: int | None
