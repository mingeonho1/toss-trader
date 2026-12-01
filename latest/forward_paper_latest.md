# Forward Paper Strategy Comparison

- Generated: `2026-12-01T21:26:19.031032+00:00`
- Session date: `2026-12-02`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.39 | fresh |
| EFA | $101.00 | fresh |
| GLD | $330.20 | fresh |
| IEF | $90.50 | fresh |
| IWM | $275.66 | fresh |
| QQQ | $669.53 | fresh |
| SCHD | $35.36 | fresh |
| SPY | $739.38 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.00 | -8.00% | -5.93% | $0.00 | 3 | $0.2991 | -12.62% | -1.21 | GLD $12.34 (-17.51%), QQQ $53.56 (-10.47%), SCHD $26.11 (+4.75%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $90.34 | -9.66% | -8.14% | $0.00 | 3 | $0.8513 | -16.12% | -1.52 | IWM $90.34 (-1.54%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.13 | -13.87% | -12.42% | $0.00 | 3 | $0.8237 | -18.57% | -1.81 | IEF $86.13 (-1.19%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.60 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
