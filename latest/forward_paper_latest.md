# Forward Paper Strategy Comparison

- Generated: `2026-11-30T21:26:13.461351+00:00`
- Session date: `2026-12-01`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.68 | fresh |
| EFA | $100.45 | fresh |
| GLD | $332.37 | fresh |
| IEF | $91.54 | fresh |
| IWM | $273.89 | fresh |
| QQQ | $658.06 | fresh |
| SCHD | $35.46 | fresh |
| SPY | $733.18 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $91.24 | -8.76% | -6.71% | $0.00 | 3 | $0.2991 | -12.62% | -1.40 | GLD $12.42 (-16.96%), QQQ $52.64 (-12.00%), SCHD $26.18 (+5.04%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $89.76 | -10.24% | -8.73% | $0.00 | 3 | $0.8513 | -16.12% | -1.66 | IWM $89.76 (-2.17%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $87.12 | -12.88% | -11.42% | $0.00 | 3 | $0.8237 | -18.57% | -1.66 | IEF $87.12 (-0.05%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.63 | cash |  |

## Latest Virtual Trades

- QQQ 200d regime filter -> IEF: SELL QQQ 0.133320 @ $657.73 cost $0.2631
- QQQ 200d regime filter -> IEF: BUY IEF 0.951719 @ $91.59 cost $0.2615

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
