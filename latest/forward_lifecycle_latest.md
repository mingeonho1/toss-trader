# Forward Lifecycle Paper (sleeve vs DCA-QQQ)

- Generated: `2026-12-31T21:26:05.212993+00:00`
- Price source: `live Toss`
- Real orders: none. Virtual fills using current prices + cost model.
- Plan start: `2026-09` · months remaining: `296`
- ⚠️ Lifecycle is beta, not alpha; leveraged; adoption undecided. See README.

## Prices

| Symbol | Price |
|---|---:|
| QQQ | $661.90 |
| QLD | $73.46 |

## Portfolios

| Portfolio | Equity | Contributed | Money Return | E target | Cash | Positions | Note |
|---|---:|---:|---:|---:|---:|---|---|
| lifecycle_sleeve | $202.03 | $240.00 | -15.82% | 2.000 | $0.00 | QLD:2.7502 | contribution $35.00 |
| dca_qqq | $222.65 | $240.00 | -7.23% | n/a | $0.00 | QQQ:0.3364 | contribution $35.00 |

## Notes

- `lifecycle_sleeve`: QQQ(1x)+QLD(2x) via policy_lifecycle glide target.
- `dca_qqq`: 100% QQQ dollar-cost averaging (benchmark).
- Dividends not modeled; synthetic-vs-real leverage tracking error not applied here.
