"""Restaurant repository — Firestore CRUD."""
from __future__ import annotations

from datetime import datetime

from google.cloud.firestore_v1 import AsyncClient, SERVER_TIMESTAMP

from app.models.restaurant import Restaurant, RestaurantCreate, RestaurantUpdate


class RestaurantRepository:
    def __init__(self, db: AsyncClient) -> None:
        self._db = db

    def _col(self):
        return self._db.collection("restaurants")

    async def get(self, restaurant_id: str) -> Restaurant | None:
        doc = await self._col().document(restaurant_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict()
        data["id"] = doc.id
        return Restaurant(**data)

    async def create(self, restaurant_id: str, data: RestaurantCreate) -> Restaurant:
        payload = data.model_dump()
        payload.update({"id": restaurant_id, "created_at": SERVER_TIMESTAMP, "updated_at": SERVER_TIMESTAMP})
        await self._col().document(restaurant_id).set(payload)
        # Retrieve to get server timestamps resolved
        return await self.get(restaurant_id)  # type: ignore[return-value]

    async def update(self, restaurant_id: str, data: RestaurantUpdate) -> Restaurant | None:
        updates = data.to_update_dict()
        if not updates:
            return await self.get(restaurant_id)
        updates["updated_at"] = SERVER_TIMESTAMP
        await self._col().document(restaurant_id).update(updates)
        return await self.get(restaurant_id)

    async def delete(self, restaurant_id: str) -> None:
        await self._col().document(restaurant_id).delete()
