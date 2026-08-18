"""Tool: verificar_zona_domicilio — delivery zone coverage check."""
from __future__ import annotations

from app.agent.schemas import VerificarZonaDomicilioInput, VerificarZonaDomicilioOutput
from app.db.repositories.menu_repo import MenuRepository
from google.cloud.firestore_v1 import AsyncClient


async def verificar_zona_domicilio(
    data: VerificarZonaDomicilioInput,
    db: AsyncClient,
) -> VerificarZonaDomicilioOutput:
    """
    Checks if the customer's address is within a covered delivery zone.
    Matching strategy: keyword overlap (simple, no geocoding required for MVP).
    """
    address_lower = data.address_text.lower()

    zones_col = (
        db.collection("restaurants")
        .document(data.restaurant_id)
        .collection("delivery_zones")
    )
    query = zones_col.where("is_active", "==", True)

    best_match = None
    async for doc in query.stream():
        zone = doc.to_dict()
        zone["id"] = doc.id
        keywords: list[str] = zone.get("keywords", [])
        if any(kw.lower() in address_lower for kw in keywords):
            # Take first match (zones should have non-overlapping keywords)
            best_match = zone
            break

    if best_match is None:
        return VerificarZonaDomicilioOutput(
            covered=False,
            zone_id=None,
            zone_name=None,
            delivery_fee_cents=None,
            min_delivery_time_min=None,
            max_delivery_time_min=None,
            response_message=(
                "Sorry, we don't deliver to that area yet. "
                "You can still pick up your order at the restaurant! 🏪"
            ),
        )

    fee = best_match.get("delivery_fee", 0)
    min_t = best_match.get("min_delivery_time_min")
    max_t = best_match.get("max_delivery_time_min")
    time_str = f"{min_t}–{max_t} min" if min_t and max_t else ""

    return VerificarZonaDomicilioOutput(
        covered=True,
        zone_id=best_match["id"],
        zone_name=best_match.get("name"),
        delivery_fee_cents=fee,
        min_delivery_time_min=min_t,
        max_delivery_time_min=max_t,
        response_message=(
            f"Great news! We deliver to your area ({best_match.get('name', '')}) 🛵\n"
            f"Delivery fee: ${fee / 100:.2f}"
            + (f" | Est. time: {time_str}" if time_str else "")
        ),
    )


# ── Claude tool definition ─────────────────────────────────────────────────────
TOOL_DEFINITION = {
    "name": "verificar_zona_domicilio",
    "description": (
        "Check if the restaurant delivers to a customer's address and get the delivery fee. "
        "Always call this before confirming delivery coverage."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "restaurant_id": {"type": "string"},
            "address_text": {
                "type": "string",
                "description": "The customer's address as free text.",
            },
        },
        "required": ["restaurant_id", "address_text"],
    },
}
