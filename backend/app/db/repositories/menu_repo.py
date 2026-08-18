"""Menu repository — Firestore CRUD for categories and items."""
from __future__ import annotations

from google.cloud.firestore_v1 import AsyncClient, SERVER_TIMESTAMP

from app.models.menu import (
    MenuCategory,
    MenuCategoryCreate,
    MenuCategoryUpdate,
    MenuItem,
    MenuItemCreate,
    MenuItemUpdate,
)


class MenuRepository:
    def __init__(self, db: AsyncClient) -> None:
        self._db = db

    def _restaurant_ref(self, restaurant_id: str):
        return self._db.collection("restaurants").document(restaurant_id)

    def _categories_col(self, restaurant_id: str):
        return self._restaurant_ref(restaurant_id).collection("menu_categories")

    def _items_col(self, restaurant_id: str):
        return self._restaurant_ref(restaurant_id).collection("menu_items")

    # ── Categories ─────────────────────────────────────────────────────────────

    async def get_categories(self, restaurant_id: str) -> list[MenuCategory]:
        docs = self._categories_col(restaurant_id).order_by("display_order").stream()
        categories = []
        async for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            data["restaurant_id"] = restaurant_id
            categories.append(MenuCategory(**data))
        return categories

    async def create_category(
        self, restaurant_id: str, data: MenuCategoryCreate
    ) -> MenuCategory:
        ref = self._categories_col(restaurant_id).document()
        payload = data.model_dump()
        payload.update({"created_at": SERVER_TIMESTAMP, "is_active": True})
        await ref.set(payload)
        doc = await ref.get()
        d = doc.to_dict()
        d["id"] = ref.id
        d["restaurant_id"] = restaurant_id
        return MenuCategory(**d)

    async def update_category(
        self, restaurant_id: str, category_id: str, data: MenuCategoryUpdate
    ) -> MenuCategory | None:
        updates = data.to_update_dict()
        if updates:
            await self._categories_col(restaurant_id).document(category_id).update(updates)
        doc = await self._categories_col(restaurant_id).document(category_id).get()
        if not doc.exists:
            return None
        d = doc.to_dict()
        d["id"] = doc.id
        d["restaurant_id"] = restaurant_id
        return MenuCategory(**d)

    async def delete_category(self, restaurant_id: str, category_id: str) -> None:
        await self._categories_col(restaurant_id).document(category_id).delete()

    # ── Items ──────────────────────────────────────────────────────────────────

    async def get_items(
        self,
        restaurant_id: str,
        category_id: str | None = None,
        only_available: bool = True,
    ) -> list[MenuItem]:
        query = self._items_col(restaurant_id)
        if category_id:
            query = query.where("category_id", "==", category_id)  # type: ignore[assignment]
        if only_available:
            query = query.where("is_available", "==", True)  # type: ignore[assignment]
        items = []
        async for doc in query.stream():
            data = doc.to_dict()
            data["id"] = doc.id
            data["restaurant_id"] = restaurant_id
            items.append(MenuItem(**data))
        return items

    async def get_item(self, restaurant_id: str, item_id: str) -> MenuItem | None:
        doc = await self._items_col(restaurant_id).document(item_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict()
        data["id"] = doc.id
        data["restaurant_id"] = restaurant_id
        return MenuItem(**data)

    async def create_item(
        self, restaurant_id: str, data: MenuItemCreate
    ) -> MenuItem:
        ref = self._items_col(restaurant_id).document()
        payload = data.model_dump()
        payload.update({
            "created_at": SERVER_TIMESTAMP,
            "updated_at": SERVER_TIMESTAMP,
        })
        await ref.set(payload)
        return await self.get_item(restaurant_id, ref.id)  # type: ignore[return-value]

    async def update_item(
        self, restaurant_id: str, item_id: str, data: MenuItemUpdate
    ) -> MenuItem | None:
        updates = data.to_update_dict()
        if updates:
            updates["updated_at"] = SERVER_TIMESTAMP
            await self._items_col(restaurant_id).document(item_id).update(updates)
        return await self.get_item(restaurant_id, item_id)

    async def delete_item(self, restaurant_id: str, item_id: str) -> None:
        await self._items_col(restaurant_id).document(item_id).delete()
