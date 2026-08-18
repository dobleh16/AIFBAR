"""Pydantic v2 domain models — Menu."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class MenuExtra(BaseModel):
    name: str
    price: int  # cents


class MenuCategory(BaseModel):
    id: str
    restaurant_id: str
    name: str
    display_order: int = 0
    is_active: bool = True
    created_at: datetime | None = None


class MenuItem(BaseModel):
    id: str
    restaurant_id: str
    category_id: str
    name: str
    description: str = ""
    price: int  # cents
    ingredients: list[str] = Field(default_factory=list)
    available_extras: list[MenuExtra] = Field(default_factory=list)
    is_available: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None


class MenuItemCreate(BaseModel):
    category_id: str
    name: str
    description: str = ""
    price: int  # cents
    ingredients: list[str] = Field(default_factory=list)
    available_extras: list[MenuExtra] = Field(default_factory=list)
    is_available: bool = True


class MenuItemUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: int | None = None
    category_id: str | None = None
    ingredients: list[str] | None = None
    available_extras: list[MenuExtra] | None = None
    is_available: bool | None = None

    def to_update_dict(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)


class MenuCategoryCreate(BaseModel):
    name: str
    display_order: int = 0


class MenuCategoryUpdate(BaseModel):
    name: str | None = None
    display_order: int | None = None
    is_active: bool | None = None

    def to_update_dict(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)
