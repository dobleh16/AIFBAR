"""Tool: calcular_total — pure pricing function, no I/O."""
from __future__ import annotations

from app.agent.schemas import CalcularTotalInput, CalcularTotalOutput


def calcular_total(data: CalcularTotalInput) -> CalcularTotalOutput:
    """Compute order totals deterministically.  No database access."""
    items_subtotal = 0
    for line in data.items:
        extras_cost = sum(e.get("price_cents", 0) for e in line.extras)
        line_total = (line.unit_price_cents + extras_cost) * line.quantity
        items_subtotal += line_total

    delivery_fee = data.delivery_fee_cents if data.delivery_type == "delivery" else 0
    total = items_subtotal + delivery_fee
    missing = max(0, data.min_order_amount_cents - items_subtotal)

    # Build human-readable summary
    lines = []
    for line in data.items:
        extras_cost = sum(e.get("price_cents", 0) for e in line.extras)
        unit = line.unit_price_cents + extras_cost
        lines.append(
            f"  • {line.quantity}x {line.name}: ${unit / 100:.2f} ea = ${unit * line.quantity / 100:.2f}"
        )
    summary_parts = "\n".join(lines)
    summary = f"Order summary:\n{summary_parts}\n"
    if delivery_fee:
        summary += f"  Delivery fee: ${delivery_fee / 100:.2f}\n"
    summary += f"  TOTAL: ${total / 100:.2f}"
    if missing:
        summary += f"\n  ⚠️ Minimum order not met — need ${missing / 100:.2f} more."

    return CalcularTotalOutput(
        items_subtotal_cents=items_subtotal,
        delivery_fee_cents=delivery_fee,
        total_cents=total,
        meets_minimum=missing == 0,
        missing_for_minimum_cents=missing,
        formatted_summary=summary,
    )


# ── Claude tool definition ─────────────────────────────────────────────────────
TOOL_DEFINITION = {
    "name": "calcular_total",
    "description": (
        "Calculate the order subtotal, delivery fee, and grand total. "
        "Also checks if the minimum order amount is met. "
        "Always call this before confirming a total to the customer."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "description": "List of order lines.",
                "items": {
                    "type": "object",
                    "properties": {
                        "item_id": {"type": "string"},
                        "name": {"type": "string"},
                        "unit_price_cents": {"type": "integer"},
                        "quantity": {"type": "integer"},
                        "extras": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "price_cents": {"type": "integer"},
                                },
                                "required": ["name", "price_cents"],
                            },
                        },
                    },
                    "required": ["item_id", "name", "unit_price_cents", "quantity"],
                },
            },
            "delivery_type": {
                "type": "string",
                "enum": ["pickup", "delivery"],
            },
            "delivery_fee_cents": {
                "type": "integer",
                "description": "Delivery fee in cents (from verificar_zona_domicilio).",
                "default": 0,
            },
            "min_order_amount_cents": {
                "type": "integer",
                "description": "Restaurant minimum order amount in cents.",
                "default": 0,
            },
        },
        "required": ["items", "delivery_type"],
    },
}
