# Forward Paper Strategy Comparison

- Generated: `2026-12-29T21:26:03.727574+00:00`
- Session date: `2026-12-30`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.35 | fresh |
| EFA | $99.90 | fresh |
| GLD | $324.11 | fresh |
| IEF | $90.52 | fresh |
| IWM | $266.40 | fresh |
| QQQ | $674.22 | fresh |
| SCHD | $34.97 | fresh |
| SPY | $735.97 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $91.86 | -8.14% | -6.08% | $0.00 | 3 | $0.2991 | -12.62% | -0.86 | GLD $12.11 (-19.03%), QQQ $53.93 (-9.84%), SCHD $25.82 (+3.59%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $87.31 | -12.69% | -11.23% | $0.00 | 3 | $0.8513 | -16.76% | -1.62 | IWM $87.31 (-4.84%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.15 | -13.85% | -12.40% | $0.00 | 3 | $0.8237 | -18.57% | -1.50 | IEF $86.15 (-1.16%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -2.98 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
