# Forward Paper Strategy Comparison

- Generated: `2026-12-15T21:26:04.605935+00:00`
- Session date: `2026-12-16`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.53 | fresh |
| EFA | $95.75 | fresh |
| GLD | $339.69 | fresh |
| IEF | $92.16 | fresh |
| IWM | $256.89 | fresh |
| QQQ | $628.10 | fresh |
| SCHD | $33.01 | fresh |
| SPY | $689.58 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $87.31 | -12.69% | -10.73% | $0.00 | 3 | $0.2991 | -12.62% | -1.90 | GLD $12.69 (-15.13%), QQQ $50.24 (-16.01%), SCHD $24.37 (-2.21%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $84.19 | -15.81% | -14.39% | $0.00 | 3 | $0.8513 | -16.76% | -2.43 | IWM $84.19 (-8.24%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $87.71 | -12.29% | -10.82% | $0.00 | 3 | $0.8237 | -18.57% | -1.39 | IEF $87.71 (+0.63%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.25 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
