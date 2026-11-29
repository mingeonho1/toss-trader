# Forward Paper Strategy Comparison

- Generated: `2026-11-29T21:25:53.201976+00:00`
- Session date: `2026-11-30`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.67 | fresh |
| EFA | $101.35 | fresh |
| GLD | $335.00 | fresh |
| IEF | $91.70 | fresh |
| IWM | $275.05 | fresh |
| QQQ | $650.55 | fresh |
| SCHD | $35.85 | fresh |
| SPY | $731.30 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $91.03 | -8.97% | -6.93% | $0.00 | 3 | $0.2991 | -12.62% | -1.46 | GLD $12.52 (-16.31%), QQQ $52.04 (-13.01%), SCHD $26.47 (+6.20%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $90.14 | -9.86% | -8.34% | $0.00 | 3 | $0.8513 | -16.12% | -1.59 | IWM $90.14 (-1.75%) |  |
| QQQ 200d regime filter -> IEF | rebalance | QQQ:100% | $86.73 | -13.27% | -11.81% | $0.00 | 1 | $0.2991 | -18.57% | -1.74 | QQQ $86.73 (-13.01%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.66 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
