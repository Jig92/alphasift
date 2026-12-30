import json
import sys

import pytest

from alphasift.cli import main
from alphasift.config import Config
from alphasift.mcp import MCPServer
from alphasift.models import ScreenResult
from alphasift.server import build_api_response, build_html_response, build_screen_post_response


def test_active_catalogs_and_english_workbench(tmp_path):
    cfg = Config(data_dir=tmp_path)
    status, payload = build_api_response(cfg, "/markets")
    assert status == 200
    us, india = payload["markets"]
    assert (us["id"], us["currency"], us["benchmark"]) == ("us", "USD", "SPY")
    assert (india["id"], india["currency"], india["benchmark"]) == ("in", "INR", "^NSEI")
    assert india["yahoo_suffixes"] == ("NS", "BO")
    assert build_api_response(cfg, "/markets", query="market=cn")[0] == 404

    _, payload = build_api_response(cfg, "/strategies")
    assert {item["name"]: item["market_scope"] for item in payload["strategies"]} == {
        "global_value": ["us", "in"],
        "us_momentum_quality": ["us"],
    }
    assert build_api_response(cfg, "/patterns")[1]["patterns"] == []

    status, page = build_html_response(cfg, "/ui")
    assert status == 200
    assert '<html lang="en"' in page
    assert 'const ACTIVE_MARKETS = ["us", "in"]' in page
    assert 'localStorage.getItem("alphasift_wb_lang")' not in page

    status, page = build_html_response(cfg, "/daily-report.html")
    assert status == 200
    assert '<html lang="en"' in page
    assert "United States" in page and "India" in page


@pytest.mark.parametrize("market,symbol", [("us", "AAPL"), ("in", "RELIANCE.NS")])
def test_screen_entry_points_choose_active_market(monkeypatch, tmp_path, market, symbol):
    seen = []

    def fake_screen(strategy, **kwargs):
        from alphasift.models import Pick

        seen.append((strategy, kwargs["market"]))
        return ScreenResult(strategy=strategy, market=kwargs["market"], picks=[Pick(rank=1, code=symbol, name=symbol, final_score=82, screen_score=82)])

    monkeypatch.setattr("alphasift.cli.screen", fake_screen)
    monkeypatch.setattr("alphasift.server.screen", fake_screen)
    monkeypatch.setattr("alphasift.mcp.screen", fake_screen)
    args = {"strategy": "global_value", "use_llm": False}
    argv = ["alphasift", "screen", "global_value", "--no-llm"]
    if market == "in":
        args["market"] = market
        argv.extend(["--market", market])

    monkeypatch.setattr(sys, "argv", argv)
    main()

    cfg = Config(data_dir=tmp_path)
    status, payload = build_screen_post_response(cfg, json.dumps(args).encode(), allow_screen=True)
    assert status == 200
    assert payload["result"]["picks"][0]["code"] == symbol
    assert build_screen_post_response(
        cfg, b'{"market":"hk","strategy":"global_value"}', allow_screen=True,
    )[0] == 400

    mcp = MCPServer(cfg)
    result = mcp._handle_screen(args)
    assert result["market"] == market
    with pytest.raises(ValueError, match="Unsupported market"):
        mcp._handle_screen({"strategy": "global_value", "market": "hk"})

    assert seen == [("global_value", market)] * 3
