"""Menu REST endpoints — for dashboard use."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.db.firestore import get_db
from app.db.repositories.menu_repo import MenuRepository
from app.models.menu import (
    MenuCategory,
    MenuCategoryCreate,
    MenuCategoryUpdate,
    MenuItem,
    MenuItemCreate,
    MenuItemUpdate,
)
from app.dependencies import get_restaurant_id

router = APIRouter()


def _menu_repo() -> MenuRepository:
    return MenuRepository(get_db())


# ── Categories ─────────────────────────────────────────────────────────────────

@router.get("/categories", response_model=list[MenuCategory])
async def list_categories(
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> list[MenuCategory]:
    return await repo.get_categories(restaurant_id)


@router.post("/categories", response_model=MenuCategory, status_code=201)
async def create_category(
    data: MenuCategoryCreate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> MenuCategory:
    return await repo.create_category(restaurant_id, data)


@router.patch("/categories/{category_id}", response_model=MenuCategory)
async def update_category(
    category_id: str,
    data: MenuCategoryUpdate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> MenuCategory:
    result = await repo.update_category(restaurant_id, category_id, data)
    if result is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return result


@router.delete("/categories/{category_id}", status_code=204)
async def delete_category(
    category_id: str,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> None:
    await repo.delete_category(restaurant_id, category_id)


# ── Items ──────────────────────────────────────────────────────────────────────

@router.get("/items", response_model=list[MenuItem])
async def list_items(
    restaurant_id: str = Depends(get_restaurant_id),
    category_id: str | None = None,
    only_available: bool = False,
    repo: MenuRepository = Depends(_menu_repo),
) -> list[MenuItem]:
    return await repo.get_items(restaurant_id, category_id, only_available)


@router.post("/items", response_model=MenuItem, status_code=201)
async def create_item(
    data: MenuItemCreate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> MenuItem:
    return await repo.create_item(restaurant_id, data)


@router.patch("/items/{item_id}", response_model=MenuItem)
async def update_item(
    item_id: str,
    data: MenuItemUpdate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> MenuItem:
    result = await repo.update_item(restaurant_id, item_id, data)
    if result is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return result


@router.delete("/items/{item_id}", status_code=204)
async def delete_item(
    item_id: str,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: MenuRepository = Depends(_menu_repo),
) -> None:
    await repo.delete_item(restaurant_id, item_id)
