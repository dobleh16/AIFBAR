"""FastAPI dependency injection helpers."""
from __future__ import annotations

from fastapi import Header, HTTPException


async def get_restaurant_id(x_restaurant_id: str = Header(...)) -> str:
    """
    Extract restaurant_id from the X-Restaurant-Id header.
    The frontend sends the Firebase Auth UID of the logged-in restaurant owner.
    In production this should be validated against a Firebase ID token.
    """
    if not x_restaurant_id:
        raise HTTPException(status_code=401, detail="Missing X-Restaurant-Id header")
    return x_restaurant_id
