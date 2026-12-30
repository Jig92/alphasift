# AlphaSift

AlphaSift screens US and Indian equities with YAML strategies. It provides a command-line interface, local Workbench, JSON API, and stdio MCP server. Screening uses deterministic rules with optional AI re-ranking.

<!-- mcp-name: io.github.ZhuLinsen/alphasift -->

## Install and run

From the repository checkout, install with Python 3.10 or newer.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'

alphasift markets
alphasift strategies
alphasift quickstart
alphasift serve --host 127.0.0.1 --port 8765
```

Open the Workbench at `/ui` on port 8765. The API exposes the market catalog at `/markets`, the strategy catalog at `/strategies`, and saved-run summaries at `/markets-digest`.

## Screen and evaluate

| Market | ID | Currency | Benchmark | Example symbol |
| --- | --- | --- | --- | --- |
| United States | `us` | USD | SPY | `NVDA` |
| India | `in` | INR | Nifty 50 | `RELIANCE.NS` |

The US is the default for commands that accept one market. India uses Yahoo's NSE (`.NS`) and BSE (`.BO`) listings. Live screening needs access to the market-data provider. Deterministic ranking requires no AI API key.

```sh
alphasift screen global_value --no-llm --save-run
alphasift screen global_value --market in --no-llm --save-run
alphasift screen us_momentum_quality --no-llm
alphasift evaluate-strategies --market in --window 5,10,20 --explain
alphasift daily-report --markets us,in --no-news --output-html daily_report.html
```

`global_value` applies valuation and liquidity filters and sector caps in both markets. `us_momentum_quality` screens for trend strength and quality in US stocks.

## Use the MCP server

Configure your MCP client to start the checkout's executable with the `mcp` argument.

```json
{
  "mcpServers": {
    "alphasift": {
      "command": "/absolute/path/to/alphasift/.venv/bin/alphasift",
      "args": ["mcp"]
    }
  }
}
```

Start with `alphasift_markets`, `alphasift_list_strategies`, and `alphasift_screen`. The `global_market_screen` prompt walks through a US or India screen.

## Development checks

```sh
ruff check alphasift tests
env -u GITHUB_TOKEN -u GH_TOKEN python -m pytest -q -p no:cacheprovider
```
