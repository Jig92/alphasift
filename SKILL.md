---
name: alphasift
description: Screen, compare, and evaluate stocks in the United States and India using AlphaSift.
---

# AlphaSift

Use `alphasift markets` or the MCP tool `alphasift_markets` to confirm the market. The supported IDs are `us` (default) and `in`. Preserve India listing suffixes such as `.NS` and `.BO`.

Use `alphasift strategies` or `alphasift_list_strategies` to find eligible YAML strategies. `global_value` covers both markets, and `us_momentum_quality` covers the US.

## Workflow

1. Run `alphasift screen global_value --market us --no-llm --explain`, or use `--market in`. Start with deterministic screening unless the user requests AI ranking.
2. Summarize the ranking factors, filter counts, data warnings, and market benchmark in English. Keep provider-supplied symbols and company names intact.
3. Add `--save-run` when the user wants to track results. Evaluate saved runs with `alphasift evaluate-strategies --market us --window 5,10,20 --explain` or select India explicitly. Incomplete windows remain pending.
4. Build an English digest with `alphasift daily-report --markets us,in --no-news --output-html daily_report.html`. The HTTP and MCP digest endpoints use saved runs.

When provider access fails, report the failed check. Keep screening output grounded in supplied data.
