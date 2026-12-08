# Forward Lifecycle Paper (sleeve vs DCA-QQQ)

- Generated: `2026-12-08T08:20:28.456735+00:00`
- Price source: `live Toss`
- Real orders: none. Virtual fills using current prices + cost model.
- Plan start: `2026-09` · months remaining: `297`
- ⚠️ Lifecycle is beta, not alpha; leveraged; adoption undecided. See README.

## Prices

| Symbol | Price |
|---|---:|
| QQQ | $648.25 |
| QLD | $70.98 |

## Portfolios

| Portfolio | Equity | Contributed | Money Return | E target | Cash | Positions | Note |
|---|---:|---:|---:|---:|---:|---|---|
| lifecycle_sleeve | $161.51 | $205.00 | -21.22% | 2.000 | $0.00 | QLD:2.2754 |  |
| dca_qqq | $183.90 | $205.00 | -10.29% | n/a | $0.00 | QQQ:0.2837 |  |

## Notes

- `lifecycle_sleeve`: QQQ(1x)+QLD(2x) via policy_lifecycle glide target.
- `dca_qqq`: 100% QQQ dollar-cost averaging (benchmark).
- Dividends not modeled; synthetic-vs-real leverage tracking error not applied here.
