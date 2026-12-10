# Forward Paper Strategy Comparison

- Generated: `2026-12-10T21:26:03.757994+00:00`
- Session date: `2026-12-11`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.48 | fresh |
| EFA | $98.50 | fresh |
| GLD | $337.59 | fresh |
| IEF | $91.49 | fresh |
| IWM | $263.86 | fresh |
| QQQ | $630.73 | fresh |
| SCHD | $34.35 | fresh |
| SPY | $702.33 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $88.43 | -11.57% | -9.59% | $0.00 | 3 | $0.2991 | -12.62% | -1.77 | GLD $12.61 (-15.66%), QQQ $50.45 (-15.66%), SCHD $25.36 (+1.76%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $86.47 | -13.53% | -12.07% | $0.00 | 3 | $0.8513 | -16.12% | -2.09 | IWM $86.47 (-5.75%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $87.07 | -12.93% | -11.46% | $0.00 | 3 | $0.8237 | -18.57% | -1.54 | IEF $87.07 (-0.10%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.36 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
