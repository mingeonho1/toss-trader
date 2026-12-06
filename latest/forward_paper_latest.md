# Forward Paper Strategy Comparison

- Generated: `2026-12-06T21:25:58.423600+00:00`
- Session date: `2026-12-07`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.44 | fresh |
| EFA | $101.46 | fresh |
| GLD | $347.40 | fresh |
| IEF | $90.98 | fresh |
| IWM | $274.81 | fresh |
| QQQ | $647.61 | fresh |
| SCHD | $35.73 | fresh |
| SPY | $723.30 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $91.17 | -8.83% | -6.79% | $0.00 | 3 | $0.2991 | -12.62% | -1.31 | GLD $12.98 (-13.21%), QQQ $51.80 (-13.40%), SCHD $26.38 (+5.85%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $90.06 | -9.94% | -8.42% | $0.00 | 3 | $0.8513 | -16.12% | -1.52 | IWM $90.06 (-1.84%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.59 | -13.41% | -11.96% | $0.00 | 3 | $0.8237 | -18.57% | -1.66 | IEF $86.59 (-0.66%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.46 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
