# Forward Paper Strategy Comparison

- Generated: `2026-12-31T21:26:03.818304+00:00`
- Session date: `2027-01-01`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.41 | fresh |
| EFA | $99.09 | fresh |
| GLD | $327.35 | fresh |
| IEF | $89.67 | fresh |
| IWM | $259.64 | fresh |
| QQQ | $661.90 | fresh |
| SCHD | $34.52 | fresh |
| SPY | $722.23 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $90.66 | -9.34% | -7.30% | $0.00 | 3 | $0.2991 | -12.62% | -1.04 | GLD $12.23 (-18.22%), QQQ $52.95 (-11.49%), SCHD $25.49 (+2.25%) |  |
| Dual momentum top1 -> IEF | rebalance | QQQ:100% | $84.50 | -15.50% | -14.08% | $0.00 | 5 | $1.3600 | -16.76% | -2.04 | QQQ $84.50 (-0.05%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $85.34 | -14.66% | -13.23% | $0.00 | 3 | $0.8237 | -18.57% | -1.59 | IEF $85.34 (-2.09%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -2.95 | cash |  |

## Latest Virtual Trades

- Dual momentum top1 -> IEF: SELL IWM 0.327728 @ $259.51 cost $0.2551
- Dual momentum top1 -> IEF: BUY QQQ 0.127660 @ $662.23 cost $0.2536

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
