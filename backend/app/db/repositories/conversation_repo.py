"""Conversation repository — Firestore persistence with subcollection for full history."""
from __future__ import annotations

from datetime import datetime

from google.cloud.firestore_v1 import AsyncClient, SERVER_TIMESTAMP

from app.models.conversation import Conversation, ConversationCreate, Message

MAX_EMBEDDED_MESSAGES = 50  # cap in the root document


class ConversationRepository:
    def __init__(self, db: AsyncClient) -> None:
        self._db = db

    def _conv_col(self, restaurant_id: str):
        return (
            self._db.collection("restaurants")
            .document(restaurant_id)
            .collection("conversations")
        )

    def _conv_doc(self, restaurant_id: str, conversation_id: str):
        return self._conv_col(restaurant_id).document(conversation_id)

    def _msgs_col(self, restaurant_id: str, conversation_id: str):
        return self._conv_doc(restaurant_id, conversation_id).collection("messages")

    async def get(self, restaurant_id: str, conversation_id: str) -> Conversation | None:
        doc = await self._conv_doc(restaurant_id, conversation_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict()
        data["id"] = doc.id
        data["restaurant_id"] = restaurant_id
        return Conversation(**data)

    async def create(
        self, restaurant_id: str, data: ConversationCreate
    ) -> Conversation:
        conv_id = data.customer_phone  # one active conversation per phone
        payload = {
            "id": conv_id,
            "restaurant_id": restaurant_id,
            "customer_phone": data.customer_phone,
            "customer_name": data.customer_name,
            "language": data.language,
            "status": "active",
            "current_order_draft": None,
            "messages": [],
            "last_message_at": SERVER_TIMESTAMP,
            "escalated_at": None,
            "closed_at": None,
        }
        await self._conv_doc(restaurant_id, conv_id).set(payload)
        return await self.get(restaurant_id, conv_id)  # type: ignore[return-value]

    async def get_or_create(
        self, restaurant_id: str, customer_phone: str
    ) -> Conversation:
        conv = await self.get(restaurant_id, customer_phone)
        if conv is None:
            conv = await self.create(
                restaurant_id,
                ConversationCreate(
                    customer_phone=customer_phone,
                    restaurant_id=restaurant_id,
                ),
            )
        return conv

    async def save_messages(
        self,
        restaurant_id: str,
        conversation_id: str,
        messages: list[Message],
    ) -> None:
        """
        Persist messages to both:
        - The `messages` array in the root document (last 50 for agent context).
        - The `messages` subcollection (full audit log).
        """
        # Write each new message to subcollection
        msgs_col = self._msgs_col(restaurant_id, conversation_id)
        for msg in messages:
            msg_ref = msgs_col.document()
            await msg_ref.set(msg.model_dump(mode="json"))

        # Read current messages embedded in root doc
        doc = await self._conv_doc(restaurant_id, conversation_id).get()
        current: list[dict] = doc.to_dict().get("messages", []) if doc.exists else []

        # Append new messages and keep only last MAX_EMBEDDED_MESSAGES
        new_messages = [m.model_dump(mode="json") for m in messages]
        merged = (current + new_messages)[-MAX_EMBEDDED_MESSAGES:]

        await self._conv_doc(restaurant_id, conversation_id).update(
            {
                "messages": merged,
                "last_message_at": SERVER_TIMESTAMP,
            }
        )

    async def update_draft(
        self,
        restaurant_id: str,
        conversation_id: str,
        draft: dict | None,
    ) -> None:
        await self._conv_doc(restaurant_id, conversation_id).update(
            {"current_order_draft": draft}
        )

    async def update_status(
        self,
        restaurant_id: str,
        conversation_id: str,
        status: str,
        extra_fields: dict | None = None,
    ) -> None:
        updates: dict = {"status": status}
        if extra_fields:
            updates.update(extra_fields)
        await self._conv_doc(restaurant_id, conversation_id).update(updates)

    async def list_recent(
        self, restaurant_id: str, limit: int = 30
    ) -> list[Conversation]:
        query = (
            self._conv_col(restaurant_id)
            .order_by("last_message_at", direction="DESCENDING")
            .limit(limit)
        )
        conversations = []
        async for doc in query.stream():
            data = doc.to_dict()
            data["id"] = doc.id
            data["restaurant_id"] = restaurant_id
            conversations.append(Conversation(**data))
        return conversations
