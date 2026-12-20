# Forward Paper Strategy Comparison

- Generated: `2026-12-20T21:25:50.717701+00:00`
- Session date: `2026-12-21`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.58 | fresh |
| EFA | $97.66 | fresh |
| GLD | $335.00 | fresh |
| IEF | $90.96 | fresh |
| IWM | $267.33 | fresh |
| QQQ | $679.29 | fresh |
| SCHD | $34.26 | fresh |
| SPY | $728.41 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.15 | -7.85% | -5.78% | $0.00 | 3 | $0.2991 | -12.62% | -0.86 | GLD $12.52 (-16.31%), QQQ $54.34 (-9.17%), SCHD $25.30 (+1.49%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $87.61 | -12.39% | -10.92% | $0.00 | 3 | $0.8513 | -16.76% | -1.67 | IWM $87.61 (-4.51%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.57 | -13.43% | -11.98% | $0.00 | 3 | $0.8237 | -18.57% | -1.51 | IEF $86.57 (-0.68%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.14 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
