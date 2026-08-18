"""Order repository — Firestore CRUD."""
from __future__ import annotations

import uuid
from datetime import datetime

from google.cloud.firestore_v1 import AsyncClient, SERVER_TIMESTAMP, ArrayUnion

from app.models.order import Order, OrderCreate, OrderItem, OrderStatus, StatusHistoryEntry


class OrderRepository:
    def __init__(self, db: AsyncClient) -> None:
        self._db = db

    def _orders_col(self, restaurant_id: str):
        return (
            self._db.collection("restaurants")
            .document(restaurant_id)
            .collection("orders")
        )

    def _order_doc(self, restaurant_id: str, order_id: str):
        return self._orders_col(restaurant_id).document(order_id)

    @staticmethod
    def _compute_totals(items: list[OrderItem], delivery_fee: int) -> tuple[int, int]:
        """Return (subtotal_cents, total_cents)."""
        subtotal = sum(
            (item.unit_price + sum(e.price for e in item.extras)) * item.quantity
            for item in items
        )
        return subtotal, subtotal + delivery_fee

    async def get(self, restaurant_id: str, order_id: str) -> Order | None:
        doc = await self._order_doc(restaurant_id, order_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict()
        data["id"] = doc.id
        data["restaurant_id"] = restaurant_id
        return Order(**data)

    async def list_recent(
        self, restaurant_id: str, limit: int = 50
    ) -> list[Order]:
        query = (
            self._orders_col(restaurant_id)
            .order_by("created_at", direction="DESCENDING")
            .limit(limit)
        )
        orders = []
        async for doc in query.stream():
            data = doc.to_dict()
            data["id"] = doc.id
            data["restaurant_id"] = restaurant_id
            orders.append(Order(**data))
        return orders

    async def get_active_for_conversation(
        self, restaurant_id: str, conversation_id: str
    ) -> Order | None:
        """Return the most recent non-terminal order for a conversation."""
        terminal_statuses = {"delivered", "cancelled"}
        query = (
            self._orders_col(restaurant_id)
            .where("conversation_id", "==", conversation_id)
            .order_by("created_at", direction="DESCENDING")
            .limit(5)
        )
        async for doc in query.stream():
            data = doc.to_dict()
            if data.get("status") not in terminal_statuses:
                data["id"] = doc.id
                data["restaurant_id"] = restaurant_id
                return Order(**data)
        return None

    async def create(self, restaurant_id: str, data: OrderCreate) -> Order:
        order_id = str(uuid.uuid4())
        subtotal, total = self._compute_totals(data.items, data.delivery_fee)

        # Compute per-item subtotals
        items_payload = []
        for item in data.items:
            item_subtotal = (
                item.unit_price + sum(e.price for e in item.extras)
            ) * item.quantity
            items_payload.append({
                **item.model_dump(),
                "subtotal": item_subtotal,
            })

        initial_history = [
            {
                "status": "received",
                "changed_at": datetime.utcnow().isoformat(),
                "changed_by": "agent",
            }
        ]
        payload = {
            "id": order_id,
            "restaurant_id": restaurant_id,
            "conversation_id": data.conversation_id,
            "customer_phone": data.customer_phone,
            "customer_name": data.customer_name,
            "items": items_payload,
            "delivery_type": data.delivery_type,
            "delivery_address": data.delivery_address,
            "delivery_zone_id": data.delivery_zone_id,
            "delivery_fee": data.delivery_fee,
            "subtotal": subtotal,
            "total": total,
            "status": "received",
            "status_history": initial_history,
            "notes": data.notes,
            "created_at": SERVER_TIMESTAMP,
            "updated_at": SERVER_TIMESTAMP,
        }
        await self._order_doc(restaurant_id, order_id).set(payload)
        return await self.get(restaurant_id, order_id)  # type: ignore[return-value]

    async def update_status(
        self,
        restaurant_id: str,
        order_id: str,
        new_status: OrderStatus,
        changed_by: str = "human",
    ) -> Order | None:
        history_entry = {
            "status": new_status,
            "changed_at": datetime.utcnow().isoformat(),
            "changed_by": changed_by,
        }
        await self._order_doc(restaurant_id, order_id).update(
            {
                "status": new_status,
                "updated_at": SERVER_TIMESTAMP,
                "status_history": ArrayUnion([history_entry]),
            }
        )
        return await self.get(restaurant_id, order_id)
