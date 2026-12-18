# Forward Paper Strategy Comparison

- Generated: `2026-12-18T21:26:03.708804+00:00`
- Session date: `2026-12-19`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.57 | fresh |
| EFA | $97.58 | fresh |
| GLD | $334.31 | fresh |
| IEF | $90.94 | fresh |
| IWM | $266.55 | fresh |
| QQQ | $677.72 | fresh |
| SCHD | $34.26 | fresh |
| SPY | $727.44 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.00 | -8.00% | -5.94% | $0.00 | 3 | $0.2991 | -12.62% | -0.90 | GLD $12.49 (-16.48%), QQQ $54.21 (-9.38%), SCHD $25.30 (+1.49%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $87.36 | -12.64% | -11.18% | $0.00 | 3 | $0.8513 | -16.76% | -1.73 | IWM $87.36 (-4.79%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.55 | -13.45% | -12.00% | $0.00 | 3 | $0.8237 | -18.57% | -1.53 | IEF $86.55 (-0.71%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.18 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
