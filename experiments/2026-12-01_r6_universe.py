#!/usr/bin/env python3
"""R6 진단 — 실운영 캐시 유니버스 정체(_refresh_pairs 40 상한) 검증. 읽기 전용.

가설(사전 명시, decider R6): 실운영 러너(@92b7164)의 ``_refresh_pairs`` 가 REFRESH_ETPS(16) +
MSTR/COIN + HIBETA_CANDIDATES 순서로 목록을 만든 뒤 ``[:40]`` 절단 → hibeta 앞 ~22개(반도체+메가캡)만
매일 갱신되고, 나머지 hibeta·NDX_100 단일주는 09-22 근처에서 캐시가 멈춘다. 그 결과
 (a) hibeta 6종은 select_basket 의 ``h[-1].dt == today`` 필터로 '신선' 이름만 고른다(유니버스 절단),
 (b) mom_top5_ndx 는 신선도 필터가 없어 멈춘 이름을 고르고 → 엔진이 '모든 목표심볼 당일가' 를
     요구하므로 pending 이 영원히 미체결 → 현금 0.00%,
 (c) ep_gap_swing 은 멈춘 이름에서 새 진입 신호가 생길 수 없다(후보 축소).

판정 규칙(실행 전 고정):
  CONFIRMED_TRUNCATION: 신선 단일주 집합 == (캐시 ∩ 재구성한 40-상한 갱신 집합) 이고, 그 밖 단일주가
                        전부 정체(마지막 봉 < FRESH_CUTOFF) 이며 mom pending 에 정체 심볼 존재.
  PARTIAL: 위 셋 중 일부만 성립.  NOT_TRUNCATED: 갱신 집합 밖 이름도 신선.

실행: .venv/bin/python experiments/2026-12-01_r6_universe.py   (네트워크·쓰기 없음, 결과 JSON 만 저장)
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from toss_trader.models import Candle  # noqa: E402
from toss_trader.paperlab_strategies._universes import NDX_100  # noqa: E402
from toss_trader.paperlab_strategies.hibeta_basket import select_basket  # noqa: E402
from toss_trader.paperlab_strategies.hibeta_universe import HIBETA_CANDIDATES  # noqa: E402

LIVE = Path.home() / "github" / "toss-trader"
CACHE = LIVE / "data" / "_hist_cache"
PAPERLAB = LIVE / "data" / "paperlab"
OUT = ROOT / "reports" / "2026-12-01_r6_universe_results.json"
FRESH_CUTOFF = date(2026, 11, 27)
PAPER_START = date(2026, 9, 28)

# @92b7164 scripts/paperlab_run.py 상수 그대로(실운영 코드; 목록 자체는 main 과 동일 — git diff 확인).
OLD_REFRESH_ETPS = ["QQQ", "TQQQ", "SQQQ", "SPY", "SPXL", "TECL", "SOXL", "UVXY", "BSV",
                    "SMH", "BIL", "SHY", "TMF", "AGG", "PSQ", "IBIT"]
OLD_REFRESH_STOCKS_CORE = ["MSTR", "COIN"]
OLD_MAX_REFRESH = 40

HIBETA_STRATS = ["hibeta_basket", "simple_hibeta", "buffer_hibeta", "ftlt_hibeta",
                 "ftlt_hibeta_psq", "holygrail_hibeta"]
NDX_STRATS = ["mom_top5_ndx", "ep_gap_swing"]


def cache_path(sym: str) -> Path:
    return CACHE / f"{sym.replace('^', '_').replace('/', '_')}.json"


def load_rows(sym: str) -> list[dict]:
    p = cache_path(sym)
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("rows") or []


def last_bar(sym: str) -> date | None:
    rows = load_rows(sym)
    return date.fromisoformat(str(rows[-1]["d"])) if rows else None


def old_refresh_set() -> list[str]:
    """@92b7164 _refresh_pairs 재구성(캐시 존재 기준, 순서 보존, 40 상한)."""
    hib = [s for s in HIBETA_CANDIDATES if cache_path(s).exists()]
    pairs = [s for s in OLD_REFRESH_ETPS if cache_path(s).exists()]
    seen = set(pairs)
    for s in OLD_REFRESH_STOCKS_CORE + hib:
        if s not in seen and cache_path(s).exists():
            pairs.append(s)
            seen.add(s)
    return pairs[:OLD_MAX_REFRESH]


def universe_report(names: list[str], refreshed: set[str]) -> dict:
    cached = [s for s in names if cache_path(s).exists()]
    lb = {s: last_bar(s) for s in cached}
    fresh = [s for s in cached if lb[s] and lb[s] >= FRESH_CUTOFF]
    stale = [s for s in cached if not (lb[s] and lb[s] >= FRESH_CUTOFF)]
    since = Counter(lb[s].isoformat() if lb[s] else "none" for s in stale)
    return {
        "n_list": len(names), "n_cached": len(cached), "n_fresh": len(fresh), "n_stale": len(stale),
        "missing_from_cache": [s for s in names if s not in cached],
        "fresh": fresh, "stale_since": dict(sorted(since.items())),
        "stale": {s: (lb[s].isoformat() if lb[s] else None) for s in stale},
        "fresh_eq_refreshed": set(fresh) == (set(cached) & refreshed),
        "fresh_not_in_refresh": sorted(set(fresh) - refreshed),
        "refreshed_but_stale": sorted((set(cached) & refreshed) - set(fresh)),
    }


def ledger(name: str, lbars: dict[str, date | None], refreshed: set[str]) -> dict:
    d = PAPERLAB / name
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    trades = [json.loads(x) for x in (d / "trades.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    traded = sorted({t["symbol"] for t in trades if t.get("book") == "unit"})
    pending = sorted((st.get("pending") or {}).keys())
    applied = sorted((st.get("last_applied") or {}).keys())
    held = sorted(st["unit"].get("positions", {}).keys())
    eq = st.get("equity") or []
    flat = sum(1 for e in eq if abs(e[1] - 1000.0) < 1e-9)

    def stale_of(syms):
        return {s: (lbars.get(s).isoformat() if lbars.get(s) else None)
                for s in syms if not (lbars.get(s) and lbars[s] >= FRESH_CUTOFF)}

    # 체결된 단일주가 '갱신 집합' 밖인 경우(= 정체 전 체결) 체결일 표시
    outside = defaultdict(list)
    for t in trades:
        if t.get("book") == "unit" and t["symbol"] not in refreshed:
            outside[t["symbol"]].append(t["dt"])
    return {
        "sessions": len(eq), "flat_at_1000_sessions": flat,
        "last_equity": eq[-1] if eq else None, "n_trades_unit": len(trades) // 2 if trades else 0,
        "traded_symbols": traded, "traded_stale": stale_of(traded),
        "traded_outside_refresh": {k: sorted(set(v)) for k, v in outside.items()},
        "pending": pending, "pending_stale": stale_of(pending),
        "last_applied": applied, "held": held, "held_stale": stale_of(held),
        "strategy_state": st.get("strategy_state"),
    }


def to_candles(sym: str, upto: date) -> list[Candle]:
    out = []
    for r in load_rows(sym):
        dt = date.fromisoformat(str(r["d"]))
        if dt > upto:
            break
        c = float(r.get("a") or r["c"])
        k = c / float(r["c"]) if r.get("c") else 1.0
        out.append(Candle(sym, dt, float(r["o"]) * k, float(r["h"]) * k, float(r["l"]) * k, c,
                          float(r.get("v") or 0.0)))
    return out


def counterfactual_basket(asof: date, refreshed: set[str]) -> dict:
    """정체 직전 공통일(asof)에 full(캐시 전체) vs 40-상한 갱신 집합만으로 select_basket 비교(프록시)."""
    cands = [s for s in HIBETA_CANDIDATES if cache_path(s).exists() and s != "QQQ"]
    hist = {s: to_candles(s, asof) for s in ["QQQ"] + cands}
    full = select_basket(hist, cands)
    trunc = select_basket(hist, [s for s in cands if s in refreshed])
    return {"asof": asof.isoformat(), "full": sorted(full), "truncated": sorted(trunc),
            "overlap": len(set(full) & set(trunc)),
            "full_only": sorted(set(full) - set(trunc))}


def mom_replay(lbars: dict[str, date | None]) -> list[dict]:
    """@92b7164 mom_top5_ndx 결정 로직(신선도 필터 없음, 12-1 모멘텀 top5) 을 월초 결정일마다 재생."""
    uni = [s for s in NDX_100 if cache_path(s).exists()]
    series = {s: to_candles(s, date(2100, 1, 1)) for s in uni}
    qqq = [c.dt for c in to_candles("QQQ", date(2100, 1, 1)) if c.dt >= PAPER_START]
    firsts = [d for i, d in enumerate(qqq) if i == 0 or (qqq[i - 1].year, qqq[i - 1].month) != (d.year, d.month)]
    out = []
    for d in firsts:
        scores = []
        for s in uni:
            closes = [c.close for c in series[s] if c.dt <= d]
            if len(closes) < 253 or closes[-253] <= 0 or closes[-22] <= 0:
                continue
            scores.append((closes[-22] / closes[-253] - 1.0, s))
        scores.sort(reverse=True)
        picks = [s for _, s in scores[:5]]
        stale = [s for s in picks if not (lbars.get(s) and lbars[s] >= d)]
        out.append({"decision_date": d.isoformat(), "picks": picks, "stale_picks": stale,
                    "would_fill": not stale})
    return out


def main() -> int:
    refreshed_list = old_refresh_set()
    refreshed = set(refreshed_list)
    hib_stocks_refreshed = [s for s in refreshed_list if s not in OLD_REFRESH_ETPS]
    res: dict = {
        "fresh_cutoff": FRESH_CUTOFF.isoformat(),
        "old_refresh": {"n": len(refreshed_list), "list": refreshed_list,
                        "n_single_stocks": len(hib_stocks_refreshed),
                        "hibeta_covered": [s for s in HIBETA_CANDIDATES if s in refreshed]},
        "universe": {
            "hibeta": universe_report(list(HIBETA_CANDIDATES), refreshed),
            "ndx_100": universe_report(list(NDX_100), refreshed),
        },
    }
    all_syms = set(HIBETA_CANDIDATES) | set(NDX_100) | set(OLD_REFRESH_ETPS)
    lbars = {s: last_bar(s) for s in all_syms}
    res["ledgers"] = {n: ledger(n, lbars, refreshed) for n in HIBETA_STRATS + NDX_STRATS}

    # 정체 시점: 갱신 집합 밖 캐시 단일주의 마지막 봉 최빈값
    stale_dates = Counter(v for v in res["universe"]["hibeta"]["stale"].values())
    stale_dates.update(res["universe"]["ndx_100"]["stale"].values())
    asof = date.fromisoformat(stale_dates.most_common(1)[0][0])
    res["stale_mode_date"] = asof.isoformat()
    res["counterfactual_hibeta"] = counterfactual_basket(asof, refreshed)
    lbars.update({s: last_bar(s) for s in NDX_100})
    res["mom_replay"] = mom_replay(lbars)

    hib, ndx = res["universe"]["hibeta"], res["universe"]["ndx_100"]
    mom = res["ledgers"]["mom_top5_ndx"]
    conds = {
        "fresh_eq_refreshed_hibeta": hib["fresh_eq_refreshed"],
        "fresh_eq_refreshed_ndx": ndx["fresh_eq_refreshed"],
        "mom_pending_has_stale": bool(mom["pending_stale"]),
    }
    res["conditions"] = conds
    res["verdict"] = ("CONFIRMED_TRUNCATION" if all(conds.values())
                      else "NOT_TRUNCATED" if not hib["fresh_eq_refreshed"] and hib["fresh_not_in_refresh"]
                      else "PARTIAL")

    OUT.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(f"old refresh n={len(refreshed_list)} (stocks {len(hib_stocks_refreshed)})")
    for k, u in res["universe"].items():
        print(f"{k}: list={u['n_list']} cached={u['n_cached']} fresh={u['n_fresh']} stale={u['n_stale']} "
              f"since={u['stale_since']} fresh==refreshed={u['fresh_eq_refreshed']} "
              f"fresh_not_in_refresh={u['fresh_not_in_refresh']} refreshed_but_stale={u['refreshed_but_stale']}")
    for n, L in res["ledgers"].items():
        print(f"{n}: sess={L['sessions']} flat={L['flat_at_1000_sessions']} traded={len(L['traded_symbols'])} "
              f"traded_stale={L['traded_stale']} outside={L['traded_outside_refresh']} "
              f"pending_stale={L['pending_stale']} held_stale={L['held_stale']}")
    print("counterfactual:", res["counterfactual_hibeta"])
    for m in res["mom_replay"]:
        print("mom replay:", m)
    print("conditions:", conds, "->", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
