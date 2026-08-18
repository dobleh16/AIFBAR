"""Pydantic v2 domain models — Restaurant."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class BusinessHours(BaseModel):
    open: str = "09:00"   # HH:MM
    close: str = "22:00"  # HH:MM
    is_open: bool = True


class Restaurant(BaseModel):
    id: str                                        # = Firebase Auth UID
    name: str
    whatsapp_phone_id: str                         # Meta Business phone number ID
    whatsapp_token: str = Field(exclude=True)      # NEVER serialised to frontend
    business_hours: dict[str, BusinessHours] = Field(
        default_factory=lambda: {
            day: BusinessHours()
            for day in ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        }
    )
    min_order_amount: int = 0     # cents
    currency: str = "USD"
    fallback_message: str = (
        "Sorry, I'm having trouble right now. Please try again in a moment."
    )
    created_at: datetime | None = None
    updated_at: datetime | None = None


class RestaurantPublic(BaseModel):
    """Safe version that omits the WhatsApp token."""
    id: str
    name: str
    whatsapp_phone_id: str
    business_hours: dict[str, BusinessHours]
    min_order_amount: int
    currency: str
    fallback_message: str
    created_at: datetime | None = None
    updated_at: datetime | None = None


class RestaurantCreate(BaseModel):
    name: str
    whatsapp_phone_id: str
    whatsapp_token: str
    business_hours: dict[str, BusinessHours] | None = None
    min_order_amount: int = 0
    currency: str = "USD"
    fallback_message: str = (
        "Sorry, I'm having trouble right now. Please try again in a moment."
    )


class RestaurantUpdate(BaseModel):
    name: str | None = None
    business_hours: dict[str, BusinessHours] | None = None
    min_order_amount: int | None = None
    currency: str | None = None
    fallback_message: str | None = None

    def to_update_dict(self) -> dict[str, Any]:
        return self.model_dump(exclude_none=True)
