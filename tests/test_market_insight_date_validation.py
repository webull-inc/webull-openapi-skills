"""Date range validation for economic calendar and news search (API-2614)."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from webull_skill.config import SkillConfig
from webull_skill.market_data.fundamentals import get_economic_calendar
from webull_skill.market_data.news import search_news


def _cfg() -> SkillConfig:
    return SkillConfig(app_key="k", app_secret="s", region_id="hk")


# ---- economic calendar: date order + 365 day span ----

def test_calendar_start_after_end_rejected():
    sdk = MagicMock()
    out = get_economic_calendar(sdk, _cfg(), "2026-12-22", "2026-12-15")
    assert out == "Parameter error: start_date must not be later than end_date"
    sdk.data.fundamentals.get_economic_calendars.assert_not_called()


def test_calendar_span_366_days_rejected():
    sdk = MagicMock()
    out = get_economic_calendar(sdk, _cfg(), "2026-01-01", "2027-01-02")
    assert out == "Parameter error: Date range between start_date and end_date must not exceed 365 days"
    sdk.data.fundamentals.get_economic_calendars.assert_not_called()


@pytest.mark.parametrize("start,end", [
    ("2026-09-22", "2026-12-22"),  # 91 days is fine
    ("2026-01-01", "2027-01-01"),  # exactly 365 days
    ("2026-12-15", "2026-12-15"),  # same day
    ("2026-12-15", None),
    (None, "2026-12-22"),
    (None, None),
    ("", ""),                       # blank treated as not provided
])
def test_calendar_valid_ranges_call_sdk(start, end):
    sdk = MagicMock()
    sdk.data.fundamentals.get_economic_calendars.return_value = MagicMock(status_code=200, json=lambda: {"data": []})
    get_economic_calendar(sdk, _cfg(), start, end)
    sdk.data.fundamentals.get_economic_calendars.assert_called_once()


def test_calendar_bad_date_format_rejected():
    sdk = MagicMock()
    out = get_economic_calendar(sdk, _cfg(), "2026/12/01", None)
    assert out == "Parameter error: start_date must use yyyy-MM-dd format"
    sdk.data.fundamentals.get_economic_calendars.assert_not_called()


# ---- news search: order only ----

def test_news_search_start_after_end_rejected():
    sdk = MagicMock()
    out = search_news(sdk, _cfg(), "Tesla", "2026-12-22", "2026-12-15")
    assert out == "Parameter error: start_date must not be later than end_date"
    sdk.data.news.get_news_search.assert_not_called()


def test_news_search_long_range_allowed():
    sdk = MagicMock()
    sdk.data.news.get_news_search.return_value = MagicMock(status_code=200, json=lambda: {"data": []})
    search_news(sdk, _cfg(), "Tesla", "2026-01-01", "2026-12-22")
    sdk.data.news.get_news_search.assert_called_once()


# ---- institution cik: non-blank ----
@pytest.mark.parametrize("cik", ["", "   ", None])
def test_institution_holdings_blank_cik_rejected(cik):
    from webull_skill.market_data.fundamentals import get_institution_holdings
    sdk = MagicMock()
    out = get_institution_holdings(sdk, _cfg(), cik)
    assert out == "Parameter error: cik must not be empty"
    sdk.data.fundamentals.get_institution_holdings.assert_not_called()


@pytest.mark.parametrize("cik", ["", "   "])
def test_institution_holding_changes_blank_cik_rejected(cik):
    from webull_skill.market_data.fundamentals import get_institution_holding_changes
    sdk = MagicMock()
    out = get_institution_holding_changes(sdk, _cfg(), cik, "OPEN")
    assert out == "Parameter error: cik must not be empty"
    sdk.data.fundamentals.get_institution_holding_changes.assert_not_called()
