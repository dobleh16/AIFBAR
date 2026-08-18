"""Unit tests for the pricing tool — pure function, no I/O."""
from __future__ import annotations

from app.agent.schemas import CalcularTotalInput, OrderLineInput
from app.agent.tools.pricing_tool import calcular_total


def test_pickup_order_no_delivery_fee():
    data = CalcularTotalInput(
        items=[
            OrderLineInput(
                item_id="item1",
                name="Burger",
                unit_price_cents=1000,
                quantity=2,
                extras=[],
            )
        ],
        delivery_type="pickup",
        delivery_fee_cents=300,  # should be ignored for pickup
        min_order_amount_cents=0,
    )
    result = calcular_total(data)
    assert result.items_subtotal_cents == 2000
    assert result.delivery_fee_cents == 0
    assert result.total_cents == 2000
    assert result.meets_minimum is True


def test_delivery_order_with_extras():
    data = CalcularTotalInput(
        items=[
            OrderLineInput(
                item_id="item1",
                name="Pizza",
                unit_price_cents=1500,
                quantity=1,
                extras=[{"name": "Extra cheese", "price_cents": 200}],
            )
        ],
        delivery_type="delivery",
        delivery_fee_cents=500,
        min_order_amount_cents=2000,
    )
    result = calcular_total(data)
    assert result.items_subtotal_cents == 1700
    assert result.delivery_fee_cents == 500
    assert result.total_cents == 2200
    assert result.meets_minimum is False
    assert result.missing_for_minimum_cents == 300


def test_meets_minimum_exactly():
    data = CalcularTotalInput(
        items=[
            OrderLineInput(
                item_id="item1",
                name="Tacos",
                unit_price_cents=500,
                quantity=4,
                extras=[],
            )
        ],
        delivery_type="delivery",
        delivery_fee_cents=200,
        min_order_amount_cents=2000,
    )
    result = calcular_total(data)
    assert result.items_subtotal_cents == 2000
    assert result.meets_minimum is True
    assert result.missing_for_minimum_cents == 0
