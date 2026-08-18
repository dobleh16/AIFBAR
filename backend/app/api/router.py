"""API router — assembles all v1 sub-routers."""
from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import menu, orders, restaurants, webhook

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(webhook.router, prefix="/webhook", tags=["Webhook"])
api_router.include_router(menu.router, prefix="/menu", tags=["Menu"])
api_router.include_router(orders.router, prefix="/orders", tags=["Orders"])
api_router.include_router(restaurants.router, prefix="/restaurants", tags=["Restaurants"])
