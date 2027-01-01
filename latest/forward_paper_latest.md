# Forward Paper Strategy Comparison

- Generated: `2027-01-01T21:25:45.639528+00:00`
- Session date: `2027-01-02`
- Real orders: none. These are virtual fills using current prices plus the cost model.
- Cost model: roundtrip `70bps`
- Purpose: operational validation and cost/turnover observation, not statistical ranking.

## Current Prices

| Symbol | Price | Freshness |
|---|---:|---|
| BIL | $91.42 | fresh |
| EFA | $99.06 | fresh |
| GLD | $327.06 | fresh |
| IEF | $89.69 | fresh |
| IWM | $259.30 | fresh |
| QQQ | $661.97 | fresh |
| SCHD | $34.54 | fresh |
| SPY | $722.48 | fresh |

## Portfolios

| Strategy | Mode | Target | Equity | Money Return | TWR | Cash | Trades | Cost | MDD | Sharpe | Positions | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Lump-sum ETF baseline QQQ60/SCHD25/GLD15 | buy_once | GLD:15%, QQQ:60%, SCHD:25% | $90.68 | -9.32% | -7.29% | $0.00 | 3 | $0.2991 | -12.62% | -1.04 | GLD $12.22 (-18.29%), QQQ $52.95 (-11.48%), SCHD $25.50 (+2.32%) |  |
| Dual momentum top1 -> IEF | rebalance | QQQ:100% | $84.51 | -15.49% | -14.07% | $0.00 | 5 | $1.3600 | -16.76% | -2.02 | QQQ $84.51 (-0.04%) |  |
| QQQ 200d regime filter -> IEF | rebalance | IEF:100% | $85.36 | -14.64% | -13.21% | $0.00 | 3 | $0.8237 | -18.57% | -1.58 | IEF $85.36 (-2.07%) |  |
| SMA 20/60 trend top3 | rebalance | cash | $90.19 | -9.81% | -7.40% | $90.19 | 16 | $2.4400 | -9.21% | -2.93 | cash |  |

## Latest Virtual Trades

- No virtual trades on this run.

## Notes

- `lumpsum_etf` is a one-time ETF buy-and-hold baseline, not DCA.
- Rejected strategy candidates are not included in the default forward ledger; see the latest strategy gate report.
- Monthly/daily signal periods are stored in the state file, so watch-mode runs do not recompute monthly signals every 5 minutes.
- Stale cache prices are used for mark-to-market only; strategies with stale required symbols skip trading.
- Sharpe is shown only after at least 20 daily observations; intraday snapshots are not annualized.
- Dividends are not modeled, so SCHD/IEF-heavy strategies are structurally understated over longer windows.
