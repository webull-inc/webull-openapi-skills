"""Unit tests for SG (SGX) market support."""

from __future__ import annotations

import pytest

from webull_skill.config import SkillConfig
from webull_skill.errors import RegionValidationError, ValidationError
from webull_skill.guards import validate_stock_order
from webull_skill.region_config import get_region_config


def _cfg() -> SkillConfig:
    return SkillConfig(app_key="k", app_secret="s", region_id="sg")


def _params(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "symbol": "D05",
        "side": "BUY",
        "order_type": "LIMIT",
        "time_in_force": "DAY",
        "quantity": 100,
        "entrust_type": "QTY",
        "market": "SG",
        "limit_price": 30,
    }
    base.update(overrides)
    return base


def test_sg_region_config_supports_sg_market_and_category():
    cfg = get_region_config("sg")
    assert cfg.valid_order_markets == frozenset({"US", "SG"})
    assert "SG_STOCK" in cfg.valid_market_categories


def test_sg_limit_gtc_ok():
    validate_stock_order(_params(time_in_force="GTC"), _cfg())


def test_sg_market_day_ok():
    validate_stock_order(_params(order_type="MARKET", limit_price=None), _cfg())


def test_sg_market_order_rejects_gtc():
    with pytest.raises(ValidationError, match="SG MARKET order"):
        validate_stock_order(
            _params(order_type="MARKET", time_in_force="GTC", limit_price=None), _cfg()
        )


def test_sg_market_rejects_stop_orders():
    with pytest.raises(ValidationError, match="Invalid order_type 'STOP_LOSS' for SG market"):
        validate_stock_order(_params(order_type="STOP_LOSS", limit_price=None, stop_price=29), _cfg())


def test_sg_market_rejects_gtd():
    with pytest.raises(ValidationError, match="Invalid time_in_force 'GTD' for SG market"):
        validate_stock_order(_params(time_in_force="GTD"), _cfg())


def test_us_market_in_sg_region_allows_stop_loss():
    validate_stock_order(
        _params(market="US", symbol="AAPL", quantity=1, order_type="STOP_LOSS", limit_price=None, stop_price=99),
        _cfg(),
    )


def test_hk_market_rejected_in_sg_region():
    with pytest.raises(RegionValidationError):
        validate_stock_order(_params(market="HK"), _cfg())


def test_sgd_notional_limit():
    val, ccy = _cfg().get_max_notional_for_market("SG")
    assert (val, ccy) == (13_000.0, "SGD")
    with pytest.raises(ValidationError, match="max_order_notional_sgd"):
        validate_stock_order(_params(quantity=500, limit_price=30), _cfg())
