# Prices

This is the only place a price lives in this repository. The code reads this table; no price is typed anywhere else.

**Read on 2026-12-05** from the Claude API pricing page: https://platform.claude.com/docs/en/about-claude/pricing
(standard prices on the Claude API, in US dollars, per million tokens). Prices change. Read the page again on the day
you run, and change the numbers here if they moved.

| Model ID | Prompt tokens up to | Input, dollars per million tokens | Output, dollars per million tokens |
|---|---|---|---|
| claude-haiku-5-5 | 100000 | 0.10 | 0.50 |
| claude-haiku-5-5 | no limit | 0.50 | 2.50 |
| claude-sonnet-5-5 | no limit | 2.00 | 10.00 |

Notes from the same page:
- Claude Haiku 5.5 has two prices. A request whose prompt is over 100,000 tokens pays the higher one. Every request
  in this course is far below that line.
- Output tokens include the model's thinking, so they are counted and paid like the words you see.
- Prompt caching and the Batch API lower these prices. This repository does not use them.

## Prompt caching prices (only Inspect's runs use caching here)

Read on 2026-12-05 from the same page. Inspect's Anthropic provider caches prompts on its own, so its logs report
cache writes and cache reads; tools/inspect_log_summary.py prices them from this table.

| Model ID | 5-minute cache write, dollars per million tokens | Cache read, dollars per million tokens |
|---|---|---|
| claude-haiku-5-5 | 0.125 | 0.01 |
| claude-sonnet-5-5 | 2.50 | 0.10 |
