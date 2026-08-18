"""Tool: consultar_menu — fetches menu from Firestore."""
from __future__ import annotations

from app.agent.schemas import ConsultarMenuInput, ConsultarMenuOutput, MenuItemOut
from app.db.repositories.menu_repo import MenuRepository
from app.db.repositories.restaurant_repo import RestaurantRepository


async def consultar_menu(
    data: ConsultarMenuInput,
    menu_repo: MenuRepository,
    restaurant_repo: RestaurantRepository,
) -> ConsultarMenuOutput:
    restaurant = await restaurant_repo.get(data.restaurant_id)
    currency = restaurant.currency if restaurant else "USD"

    categories = await menu_repo.get_categories(data.restaurant_id)
    active_categories = {c.id: c.name for c in categories if c.is_active}

    items = await menu_repo.get_items(
        data.restaurant_id,
        category_id=data.category_id,
        only_available=data.only_available,
    )

    items_out = [
        MenuItemOut(
            item_id=item.id,
            name=item.name,
            description=item.description,
            price_cents=item.price,
            category=active_categories.get(item.category_id, "Other"),
            ingredients=item.ingredients,
            extras=[
                {"name": e.name, "price_cents": e.price}
                for e in item.available_extras
            ],
            is_available=item.is_available,
        )
        for item in items
    ]

    return ConsultarMenuOutput(
        items=items_out,
        categories=list(active_categories.values()),
        currency=currency,
    )


# ── Claude tool definition ─────────────────────────────────────────────────────
TOOL_DEFINITION = {
    "name": "consultar_menu",
    "description": (
        "Retrieve the restaurant menu. Call this before mentioning any dish, "
        "price, or ingredient. Optionally filter by category."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "restaurant_id": {"type": "string", "description": "The restaurant's unique ID."},
            "category_id": {
                "type": "string",
                "description": "Optional category ID to filter items.",
            },
            "only_available": {
                "type": "boolean",
                "description": "If true, return only available items. Default: true.",
                "default": True,
            },
        },
        "required": ["restaurant_id"],
    },
}
