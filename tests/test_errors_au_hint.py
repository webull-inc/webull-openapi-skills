from webull_skill.errors import _get_market_data_hint


def test_au_hint_uses_au_link_only():
    hint = _get_market_data_hint("AU")
    assert "https://www.webullapp.com.au/center/mall?targetTab=2" in hint
    assert "webullapp.hk" not in hint
    assert "https://www.webullapp.com/quote" not in hint
