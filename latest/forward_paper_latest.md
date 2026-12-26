# Forward Paper Strategy Comparison

- Generated: `2026-12-26T21:25:45.538406+00:00`
- Session date: `2026-12-27`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.33 | fresh |
| EFA | $100.51 | fresh |
| GLD | $332.80 | fresh |
| IEF | $90.73 | fresh |
| IWM | $268.00 | fresh |
| QQQ | $679.75 | fresh |
| SCHD | $34.87 | fresh |
| SPY | $739.82 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.56 | -7.44% | -5.37% | $0.00 | 3 | $0.2991 | -12.62% | -0.76 | GLD $12.43 (-16.86%), QQQ $54.37 (-9.10%), SCHD $25.75 (+3.30%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $87.83 | -12.17% | -10.69% | $0.00 | 3 | $0.8513 | -16.76% | -1.56 | IWM $87.83 (-4.27%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.35 | -13.65% | -12.20% | $0.00 | 3 | $0.8237 | -18.57% | -1.49 | IEF $86.35 (-0.93%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.03 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
