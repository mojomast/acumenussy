"""Tests for module_c — integration-heavy tests."""

import pytest


def test_order_processor_basic():
    from src.module_c import OrderProcessor
    proc = OrderProcessor(
        inventory={"SKU001": 100, "SKU002": 50},
        pricing_rules={"SKU001": {"price": 10.0}, "SKU002": {"price": 20.0}},
    )
    order = {"items": [{"sku": "SKU001", "quantity": 2}]}
    result = proc.process_order(order)
    assert result["status"] == "confirmed"
    assert result["total"] == 20.0


def test_order_processor_bulk_discount():
    from src.module_c import OrderProcessor
    proc = OrderProcessor(
        inventory={"SKU001": 100},
        pricing_rules={"SKU001": {"price": 10.0, "discount": 0.05}},
    )
    order = {"items": [{"sku": "SKU001", "quantity": 10}]}
    result = proc.process_order(order)
    assert result["status"] == "confirmed"


def test_order_processor_out_of_stock():
    from src.module_c import OrderProcessor
    proc = OrderProcessor(
        inventory={"SKU001": 2},
        pricing_rules={"SKU001": {"price": 10.0}},
    )
    order = {"items": [{"sku": "SKU001", "quantity": 5}]}
    result = proc.process_order(order)
    assert result["status"] == "partial"


def test_order_processor_unknown_sku():
    from src.module_c import OrderProcessor
    proc = OrderProcessor(inventory={}, pricing_rules={})
    order = {"items": [{"sku": "MISSING", "quantity": 1}]}
    result = proc.process_order(order)
    assert result["status"] == "error"


def test_check_inventory():
    from src.module_c import OrderProcessor
    proc = OrderProcessor(
        inventory={"SKU001": 50},
        pricing_rules={"SKU001": {"price": 10.0}},
    )
    assert proc.check_inventory("SKU001", 10) is True
    assert proc.check_inventory("SKU001", 100) is False


def test_restock_recommendations():
    from src.module_c import OrderProcessor
    proc = OrderProcessor(
        inventory={"SKU001": 3, "SKU002": 50},
        pricing_rules={
            "SKU001": {"price": 10.0, "restock_threshold": 10},
            "SKU002": {"price": 20.0, "restock_threshold": 10},
        },
    )
    recs = proc.get_restock_recommendations()
    assert len(recs) == 1
    assert recs[0]["sku"] == "SKU001"


def test_integration_full_order_flow():
    """Integration test: complete order processing with coupon and tax."""
    from src.module_c import OrderProcessor
    proc = OrderProcessor(
        inventory={"SKU001": 100, "SKU002": 100},
        pricing_rules={
            "SKU001": {"price": 10.0},
            "SKU002": {"price": 25.0, "discount": 0.1},
            "coupons": {"SAVE10": 0.10},
        },
    )
    order = {
        "items": [
            {"sku": "SKU001", "quantity": 3},
            {"sku": "SKU002", "quantity": 5},
        ],
        "coupon": "SAVE10",
        "tax_rate": 0.08,
    }
    result = proc.process_order(order)
    assert result["status"] == "confirmed"
    assert result["total"] > 0
