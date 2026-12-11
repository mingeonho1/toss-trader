# Forward Paper Strategy Comparison

- Generated: `2026-12-11T21:26:04.290888+00:00`
- Session date: `2026-12-12`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.51 | fresh |
| EFA | $98.50 | fresh |
| GLD | $341.28 | fresh |
| IEF | $91.70 | fresh |
| IWM | $264.05 | fresh |
| QQQ | $641.14 | fresh |
| SCHD | $34.09 | fresh |
| SPY | $707.05 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $89.21 | -10.79% | -8.79% | $0.00 | 3 | $0.2991 | -12.62% | -1.58 | GLD $12.75 (-14.74%), QQQ $51.29 (-14.27%), SCHD $25.17 (+0.99%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $86.54 | -13.46% | -12.01% | $0.00 | 3 | $0.8513 | -16.12% | -2.06 | IWM $86.54 (-5.68%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $87.27 | -12.73% | -11.26% | $0.00 | 3 | $0.8237 | -18.57% | -1.50 | IEF $87.27 (+0.12%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.34 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
