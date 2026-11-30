# Forward Lifecycle Paper (sleeve vs DCA-QQQ)

- Generated: `2026-11-30T21:26:15.164572+00:00`
- Price source: `live Toss`
- Real orders: none. Virtual fills using current prices + cost model.
- Plan start: `2026-09` · months remaining: `297`
- ⚠️ Lifecycle is beta, not alpha; leveraged; adoption undecided. See README.

## Prices

| Symbol | Price |
|---|---:|
| QQQ | $658.06 |
| QLD | $73.31 |

## Portfolios

| Portfolio | Equity | Contributed | Money Return | E target | Cash | Positions | Note |
|---|---:|---:|---:|---:|---:|---|---|
| lifecycle_sleeve | $166.81 | $205.00 | -18.63% | 2.000 | $0.00 | QLD:2.2754 | contribution $35.00 |
| dca_qqq | $186.68 | $205.00 | -8.93% | n/a | $0.00 | QQQ:0.2837 | contribution $35.00 |

## Notes

- `lifecycle_sleeve`: QQQ(1x)+QLD(2x) via policy_lifecycle glide target.
- `dca_qqq`: 100% QQQ dollar-cost averaging (benchmark).
- Dividends not modeled; synthetic-vs-real leverage tracking error not applied here.
