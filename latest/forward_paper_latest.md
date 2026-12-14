# Forward Paper Strategy Comparison

- Generated: `2026-12-14T21:26:04.695049+00:00`
- Session date: `2026-12-15`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.52 | fresh |
| EFA | $97.55 | fresh |
| GLD | $335.40 | fresh |
| IEF | $92.01 | fresh |
| IWM | $261.66 | fresh |
| QQQ | $633.80 | fresh |
| SCHD | $33.68 | fresh |
| SPY | $699.02 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $88.10 | -11.90% | -9.92% | $0.00 | 3 | $0.2991 | -12.62% | -1.76 | GLD $12.53 (-16.21%), QQQ $50.70 (-15.25%), SCHD $24.87 (-0.23%) |  |
| Dual momentum top1 -> IEF | rebalance | IWM:100% | $85.75 | -14.25% | -12.81% | $0.00 | 3 | $0.8513 | -16.12% | -2.17 | IWM $85.75 (-6.54%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $87.57 | -12.43% | -10.96% | $0.00 | 3 | $0.8237 | -18.57% | -1.42 | IEF $87.57 (+0.46%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -3.27 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
