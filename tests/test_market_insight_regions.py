"""API-2614: market insight and news actions are available in all regions."""

from __future__ import annotations

import pytest

from webull_skill.cli import _region_market_data_error
from webull_skill.config import SkillConfig

INSIGHT_AND_NEWS_ACTIONS = [
    "market-sentiment",
    "stock-unusual-activities",
    "institution-search",
    "institution-holdings",
    "institution-holding-changes",
    "insider-transactions",
    "insider-holdings-overview",
    "economic-calendar",
    "news-search",
    "news-detail",
    "stock-news",
]

REGIONS = ["us", "hk", "jp", "sg", "th", "my", "uk", "mx", "br", "za", "au"]


def _cfg(region: str) -> SkillConfig:
    return SkillConfig(app_key="k", app_secret="s", region_id=region)


@pytest.mark.parametrize("region", REGIONS)
@pytest.mark.parametrize("action", INSIGHT_AND_NEWS_ACTIONS)
def test_insight_and_news_actions_allowed_in_all_regions(region, action):
    assert _region_market_data_error(_cfg(region), action) == ""


@pytest.mark.parametrize("region", ["hk", "jp", "sg", "au"])
def test_community_actions_still_us_only(region):
    err = _region_market_data_error(_cfg(region), "community-hot-stocks")
    assert err == "Action 'community-hot-stocks' is only supported in region 'us'"
