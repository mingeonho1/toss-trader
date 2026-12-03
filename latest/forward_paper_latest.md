# Forward Paper Strategy Comparison

- Generated: `2026-12-03T21:26:15.737940+00:00`
- Session date: `2026-12-04`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.41 | fresh |
| EFA | $102.11 | fresh |
| GLD | $342.45 | fresh |
| IEF | $90.31 | fresh |
| IWM | $276.86 | fresh |
| QQQ | $672.81 | fresh |
| SCHD | $35.59 | fresh |
| SPY | $739.72 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.89 | -7.11% | -5.02% | $0.00 | 3 | $0.2991 | -12.62% | -0.98 | GLD $12.79 (-14.45%), QQQ $53.82 (-10.03%), SCHD $26.28 (+5.43%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $90.73 | -9.27% | -7.74% | $0.00 | 3 | $0.8513 | -16.12% | -1.41 | IWM $90.73 (-1.11%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $85.95 | -14.05% | -12.61% | $0.00 | 3 | $0.8237 | -18.57% | -1.81 | IEF $85.95 (-1.39%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.54 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
