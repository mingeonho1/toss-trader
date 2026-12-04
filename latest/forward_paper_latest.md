# Forward Paper Strategy Comparison

- Generated: `2026-12-04T21:26:13.865488+00:00`
- Session date: `2026-12-05`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.44 | fresh |
| EFA | $101.56 | fresh |
| GLD | $346.83 | fresh |
| IEF | $90.87 | fresh |
| IWM | $275.74 | fresh |
| QQQ | $654.20 | fresh |
| SCHD | $35.73 | fresh |
| SPY | $727.77 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $91.67 | -8.33% | -6.27% | $0.00 | 3 | $0.2991 | -12.62% | -1.23 | GLD $12.96 (-13.35%), QQQ $52.33 (-12.52%), SCHD $26.38 (+5.85%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $90.37 | -9.63% | -8.11% | $0.00 | 3 | $0.8513 | -16.12% | -1.48 | IWM $90.37 (-1.51%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.48 | -13.52% | -12.06% | $0.00 | 3 | $0.8237 | -18.57% | -1.71 | IEF $86.48 (-0.78%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.52 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
