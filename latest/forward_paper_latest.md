# Forward Paper Strategy Comparison

- Generated: `2026-12-23T21:26:03.213736+00:00`
- Session date: `2026-12-24`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.28 | fresh |
| EFA | $99.75 | fresh |
| GLD | $331.58 | fresh |
| IEF | $90.73 | fresh |
| IWM | $267.00 | fresh |
| QQQ | $677.61 | fresh |
| SCHD | $34.55 | fresh |
| SPY | $734.69 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.10 | -7.90% | -5.83% | $0.00 | 3 | $0.2991 | -12.62% | -0.85 | GLD $12.39 (-17.16%), QQQ $54.20 (-9.39%), SCHD $25.51 (+2.35%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $87.50 | -12.50% | -11.03% | $0.00 | 3 | $0.8513 | -16.76% | -1.65 | IWM $87.50 (-4.63%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.35 | -13.65% | -12.20% | $0.00 | 3 | $0.8237 | -18.57% | -1.52 | IEF $86.35 (-0.93%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.09 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
