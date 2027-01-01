# Forward Lifecycle Paper (sleeve vs DCA-QQQ)

- Generated: `2027-01-01T21:25:47.020866+00:00`
- Price source: `live Toss`
- Real orders: none. Virtual fills using current prices + cost model.
- Plan start: `2026-09` · months remaining: `296`
- ⚠️ Lifecycle is beta, not alpha; leveraged; adoption undecided. See README.

## Prices

| Symbol | Price |
|---|---:|
| QQQ | $661.97 |
| QLD | $73.50 |

## Portfolios

| Portfolio | Equity | Contributed | Money Return | E target | Cash | Positions | Note |
|---|---:|---:|---:|---:|---:|---|---|
| lifecycle_sleeve | $202.14 | $240.00 | -15.78% | 2.000 | $0.00 | QLD:2.7502 |  |
| dca_qqq | $222.67 | $240.00 | -7.22% | n/a | $0.00 | QQQ:0.3364 |  |

## Notes

- `lifecycle_sleeve`: QQQ(1x)+QLD(2x) via policy_lifecycle glide target.
- `dca_qqq`: 100% QQQ dollar-cost averaging (benchmark).
- Dividends not modeled; synthetic-vs-real leverage tracking error not applied here.
