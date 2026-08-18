"""Tool: crear_pedido + consultar_estado_pedido — order persistence."""
from __future__ import annotations

from app.agent.schemas import (
    ConsultarEstadoPedidoInput,
    ConsultarEstadoPedidoOutput,
    CrearPedidoInput,
    CrearPedidoOutput,
)
from app.db.repositories.order_repo import OrderRepository
from app.models.order import OrderCreate, OrderItem, OrderExtra


# Status labels for both languages
STATUS_LABELS: dict[str, dict[str, str]] = {
    "received":   {"es": "Recibido",       "en": "Received"},
    "preparing":  {"es": "En preparación", "en": "Preparing"},
    "on_the_way": {"es": "En camino",      "en": "On the way"},
    "ready":      {"es": "Listo",          "en": "Ready for pickup"},
    "delivered":  {"es": "Entregado",      "en": "Delivered"},
    "cancelled":  {"es": "Cancelado",      "en": "Cancelled"},
}


async def crear_pedido(
    data: CrearPedidoInput,
    order_repo: OrderRepository,
) -> CrearPedidoOutput:
    items = [
        OrderItem(
            item_id=i.item_id,
            name=i.name,
            quantity=i.quantity,
            unit_price=i.unit_price_cents,
            extras=[OrderExtra(name=e["name"], price=e.get("price_cents", 0)) for e in i.extras],
            subtotal=(i.unit_price_cents + sum(e.get("price_cents", 0) for e in i.extras)) * i.quantity,
        )
        for i in data.items
    ]
    create_data = OrderCreate(
        conversation_id=data.conversation_id,
        customer_phone=data.customer_phone,
        customer_name=data.customer_name,
        items=items,
        delivery_type=data.delivery_type,
        delivery_address=data.delivery_address,
        delivery_zone_id=data.delivery_zone_id,
        delivery_fee=data.delivery_fee_cents,
        notes=data.notes,
    )
    order = await order_repo.create(data.restaurant_id, create_data)

    confirmation = (
        f"✅ Your order has been placed! Order #{order.id[:8].upper()}\n"
        f"Total: ${order.total / 100:.2f}\n"
        f"We'll notify you when it's ready."
    )
    return CrearPedidoOutput(
        order_id=order.id,
        status=order.status,
        total_cents=order.total,
        estimated_time_min=30,  # TODO: derive from delivery zone
        confirmation_message=confirmation,
    )


async def consultar_estado_pedido(
    data: ConsultarEstadoPedidoInput,
    order_repo: OrderRepository,
) -> ConsultarEstadoPedidoOutput:
    if data.order_id:
        order = await order_repo.get(data.restaurant_id, data.order_id)
    else:
        order = await order_repo.get_active_for_conversation(
            data.restaurant_id, data.conversation_id
        )

    if order is None:
        return ConsultarEstadoPedidoOutput(
            order_id="",
            status="unknown",
            status_label="No order found",
            items_summary="",
            total_cents=0,
            delivery_type="pickup",
            created_at="",
            status_message="I couldn't find an active order for you. Would you like to place one?",
        )

    label = STATUS_LABELS.get(order.status, {}).get("en", order.status)
    items_summary = ", ".join(
        f"{i.quantity}x {i.name}" for i in order.items
    )
    status_msg = f"Your order ({items_summary}) is currently: {label}."

    return ConsultarEstadoPedidoOutput(
        order_id=order.id,
        status=order.status,
        status_label=label,
        items_summary=items_summary,
        total_cents=order.total,
        delivery_type=order.delivery_type,
        created_at=order.created_at.isoformat() if order.created_at else "",
        status_message=status_msg,
    )


# ── Claude tool definitions ────────────────────────────────────────────────────
CREAR_PEDIDO_TOOL = {
    "name": "crear_pedido",
    "description": (
        "Persist a confirmed order to the database. Call this ONLY after the customer "
        "has explicitly confirmed all items, quantities, and delivery method."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "restaurant_id": {"type": "string"},
            "conversation_id": {"type": "string"},
            "customer_phone": {"type": "string"},
            "customer_name": {"type": "string"},
            "items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "item_id": {"type": "string"},
                        "name": {"type": "string"},
                        "quantity": {"type": "integer"},
                        "unit_price_cents": {"type": "integer"},
                        "extras": {"type": "array", "items": {"type": "object"}},
                    },
                    "required": ["item_id", "name", "quantity", "unit_price_cents"],
                },
            },
            "delivery_type": {"type": "string", "enum": ["pickup", "delivery"]},
            "delivery_address": {"type": "string"},
            "delivery_zone_id": {"type": "string"},
            "delivery_fee_cents": {"type": "integer", "default": 0},
            "notes": {"type": "string"},
        },
        "required": [
            "restaurant_id", "conversation_id", "customer_phone",
            "items", "delivery_type",
        ],
    },
}

CONSULTAR_ESTADO_TOOL = {
    "name": "consultar_estado_pedido",
    "description": "Get the current status of the customer's most recent active order.",
    "input_schema": {
        "type": "object",
        "properties": {
            "restaurant_id": {"type": "string"},
            "conversation_id": {"type": "string"},
            "order_id": {"type": "string", "description": "Optional specific order ID."},
        },
        "required": ["restaurant_id", "conversation_id"],
    },
}
