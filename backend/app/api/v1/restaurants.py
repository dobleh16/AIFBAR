"""Restaurant configuration endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.db.firestore import get_db
from app.db.repositories.restaurant_repo import RestaurantRepository
from app.models.restaurant import RestaurantCreate, RestaurantPublic, RestaurantUpdate
from app.dependencies import get_restaurant_id

router = APIRouter()


def _restaurant_repo() -> RestaurantRepository:
    return RestaurantRepository(get_db())


@router.get("/me", response_model=RestaurantPublic)
async def get_my_restaurant(
    restaurant_id: str = Depends(get_restaurant_id),
    repo: RestaurantRepository = Depends(_restaurant_repo),
) -> RestaurantPublic:
    restaurant = await repo.get(restaurant_id)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return RestaurantPublic(**restaurant.model_dump())


@router.post("/", response_model=RestaurantPublic, status_code=201)
async def create_restaurant(
    data: RestaurantCreate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: RestaurantRepository = Depends(_restaurant_repo),
) -> RestaurantPublic:
    restaurant = await repo.create(restaurant_id, data)
    return RestaurantPublic(**restaurant.model_dump())


@router.patch("/me", response_model=RestaurantPublic)
async def update_my_restaurant(
    data: RestaurantUpdate,
    restaurant_id: str = Depends(get_restaurant_id),
    repo: RestaurantRepository = Depends(_restaurant_repo),
) -> RestaurantPublic:
    restaurant = await repo.update(restaurant_id, data)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return RestaurantPublic(**restaurant.model_dump())
