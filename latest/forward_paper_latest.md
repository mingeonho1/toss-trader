# Forward Paper Strategy Comparison

- Generated: `2026-12-08T08:20:26.934870+00:00`
- Session date: `2026-12-08`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.45 | fresh |
| EFA | $101.78 | fresh |
| GLD | $346.51 | fresh |
| IEF | $90.95 | fresh |
| IWM | $272.01 | fresh |
| QQQ | $648.25 | fresh |
| SCHD | $35.48 | fresh |
| SPY | $723.98 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $91.00 | -9.00% | -6.96% | $0.00 | 3 | $0.2991 | -12.62% | -1.34 | GLD $12.95 (-13.43%), QQQ $51.85 (-13.32%), SCHD $26.20 (+5.10%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $89.15 | -10.85% | -9.36% | $0.00 | 3 | $0.8513 | -16.12% | -1.68 | IWM $89.15 (-2.84%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $86.56 | -13.44% | -11.99% | $0.00 | 3 | $0.8237 | -18.57% | -1.66 | IEF $86.56 (-0.69%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.44 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
