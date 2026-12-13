# Forward Paper Strategy Comparison

- Generated: `2026-12-13T21:25:50.266727+00:00`
- Session date: `2026-12-14`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.52 | fresh |
| EFA | $98.50 | fresh |
| GLD | $341.55 | fresh |
| IEF | $91.74 | fresh |
| IWM | $264.09 | fresh |
| QQQ | $642.32 | fresh |
| SCHD | $34.14 | fresh |
| SPY | $708.16 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $89.35 | -10.65% | -8.65% | $0.00 | 3 | $0.2991 | -12.62% | -1.53 | GLD $12.76 (-14.67%), QQQ $51.38 (-14.11%), SCHD $25.21 (+1.13%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $86.55 | -13.45% | -12.00% | $0.00 | 3 | $0.8513 | -16.12% | -2.03 | IWM $86.55 (-5.67%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $87.31 | -12.69% | -11.22% | $0.00 | 3 | $0.8237 | -18.57% | -1.47 | IEF $87.31 (+0.17%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.29 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
