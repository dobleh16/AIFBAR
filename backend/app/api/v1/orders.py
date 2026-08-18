"""Orders REST endpoints — for dashboard use."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.db.firestore import get_db
from app.db.repositories.order_repo import OrderRepository
from app.models.order import Order, OrderStatusUpdate
from app.dependencies import get_restaurant_id

router = APIRouter()


def _order_repo() -> OrderRepository:
    return OrderRepository(get_db())


@router.get("/", response_model=list[Order])
async def list_orders(
    restaurant_id: str = Depends(get_restaurant_id),
    limit: int = 50,
    repo: OrderRepository = Depends(_order_repo),
) -> list[Order]:
    return await repo.list_recent(restaurant_id, limit=limit)


@router.get("/{order_id}", response_model=Order)
async def get_order(
    order_id: str,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: OrderRepository = Depends(_order_repo),
) -> Order:
    order = await repo.get(restaurant_id, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.patch("/{order_id}/status", response_model=Order)
async def update_order_status(
    order_id: str,
    data: OrderStatusUpdate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: OrderRepository = Depends(_order_repo),
) -> Order:
    order = await repo.update_status(
        restaurant_id, order_id, data.status, data.changed_by
    )
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
