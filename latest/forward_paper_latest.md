# Forward Paper Strategy Comparison

- Generated: `2026-12-02T21:26:19.683734+00:00`
- Session date: `2026-12-03`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.40 | fresh |
| EFA | $101.72 | fresh |
| GLD | $335.20 | fresh |
| IEF | $90.42 | fresh |
| IWM | $276.61 | fresh |
| QQQ | $664.69 | fresh |
| SCHD | $35.64 | fresh |
| SPY | $738.01 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $92.01 | -7.99% | -5.93% | $0.00 | 3 | $0.2991 | -12.62% | -1.19 | GLD $12.52 (-16.26%), QQQ $53.17 (-11.12%), SCHD $26.31 (+5.57%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $90.65 | -9.35% | -7.82% | $0.00 | 3 | $0.8513 | -16.12% | -1.44 | IWM $90.65 (-1.20%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.05 | -13.95% | -12.50% | $0.00 | 3 | $0.8237 | -18.57% | -1.81 | IEF $86.05 (-1.27%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.57 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
