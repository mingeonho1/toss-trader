#!/usr/bin/env python3
"""감사: R6 (2026-12-01) 반박 시도. 읽기 전용(라이브 캐시) + 합성 패널.

A) 92b7164 mom 로직(신선도 필터 없음)으로 최신 캐시 기준 12월 결정 재생 → INTC 결함이 12월에도 이어지나.
B) main(9dc1a12 == 이 체크아웃 src) mom 로직으로 같은 캐시 재생 → 픽 전부 신선한가, 후보 수는.
C) 합성 패널 + main 엔진(PaperLab.run): 월초 픽 직후 한 종목 봉이 영구히 끊기는 경우
   - MomTop5Ndx: 몇 세션 뒤 체결/재선택되나
   - HibetaBasket(monthly_basket): 몇 세션 pending 미체결로 남나(월 고정 바스켓에 신선도 재검증 없음)
실행: .venv/bin/python experiments/audit_r6_universe.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from toss_trader.models import Candle  # noqa: E402
from toss_trader.paperlab import PaperLab  # noqa: E402
from toss_trader.paperlab_strategies.hibeta_basket import HibetaBasket  # noqa: E402
from toss_trader.paperlab_strategies.mom_top5_ndx import MomTop5Ndx  # noqa: E402

spec = importlib.util.spec_from_file_location("r6", ROOT / "experiments" / "2026-12-01_r6_universe.py")
r6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r6)


def part_a_b() -> dict:
    uni = [s for s in r6.NDX_100 if r6.cache_path(s).exists()]
    far = date(2100, 1, 1)
    hist = {s: r6.to_candles(s, far) for s in uni}
    asof = max(h[-1].dt for h in hist.values() if h)
    # A: 92b7164 logic
    sc = []
    for s, h in hist.items():
        c = [x.close for x in h]
        if len(c) >= 253 and c[-253] > 0 and c[-22] > 0:
            sc.append((c[-22] / c[-253] - 1.0, s))
    sc.sort(reverse=True)
    old = [s for _, s in sc[:5]]
    stale = [s for s in old if hist[s][-1].dt < asof]
    # B: main logic (call real decide on full history)
    st: dict = {}
    new = MomTop5Ndx(uni).decide(hist, st)
    new_stale = [s for s in new if hist[s][-1].dt < asof]
    n_fresh = sum(1 for h in hist.values() if h and h[-1].dt >= asof - timedelta(days=5))
    return {"asof": asof.isoformat(), "old_picks": old, "old_stale": stale,
            "old_intc_rank": next((i + 1 for i, (_, s) in enumerate(sc) if s == "INTC"), None),
            "main_picks": sorted(new), "main_stale": new_stale, "fresh_candidates": n_fresh}


def bdays(start: date, n: int) -> list[date]:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def synth(dead: str, dead_from: date, dates: list[date], betas: dict[str, float],
          drifts: dict[str, float]) -> dict[str, dict[date, Candle]]:
    by: dict[str, dict[date, Candle]] = {}
    q = 100.0
    px = {s: 50.0 for s in betas}
    by["QQQ"] = {}
    for s in betas:
        by[s] = {}
    for i, d in enumerate(dates):
        r = 0.01 * math.sin(i * 1.7) + 0.0003
        q *= 1 + r
        by["QQQ"][d] = Candle("QQQ", d, q, q, q, q, 1e6)
        for s, b in betas.items():
            px[s] *= 1 + b * r + drifts[s] + 0.002 * math.cos(i * (0.3 + b))
            if s == dead and d >= dead_from:
                continue
            by[s][d] = Candle(s, d, px[s], px[s], px[s], px[s], 1e6)
    return by


def run_case(kind: str) -> dict:
    dates = bdays(date(2025, 6, 2), 340)
    names = [f"S{i:02d}" for i in range(12)]
    betas = {s: 0.5 + 0.2 * i for i, s in enumerate(names)}          # S11 최고 베타
    drifts = {s: 0.0002 * i for i, s in enumerate(names)}            # S11 최고 모멘텀
    month_starts = [d for i, d in enumerate(dates) if i > 0 and dates[i - 1].month != d.month]
    start = [d for d in month_starts if dates.index(d) > 300][0]
    fill_day = dates[dates.index(start) + 1]
    by = synth("S11", fill_day, dates, betas, drifts)      # S11: 월초 결정일엔 봉 있음, 체결일부터 영구 결측
    strat = HibetaBasket(names) if kind == "hibeta" else MomTop5Ndx(names)
    lab = PaperLab(strat)
    state = lab.fresh_state(start)
    state = lab.run(state, dates, by)
    fills = state["unit"]["fills"]
    first_fill = fills[0]["dt"] if fills else None
    held = sorted({f["symbol"] for f in fills})
    end_idx = dates.index(start) + 21
    return {"kind": kind, "decision": start.isoformat(), "dead_from": fill_day.isoformat(),
            "first_fill": first_fill, "n_fills": len(fills), "filled_syms": held,
            "last_date": state["last_date"], "pending": state["pending"],
            "last_applied": state["last_applied"],
            "sessions_after_start": len([d for d in dates if d > start and d.isoformat() <= (state["last_date"] or "")]),
            "month_end_horizon": dates[min(end_idx, len(dates) - 1)].isoformat()}


def main() -> int:
    ab = part_a_b()
    print("A/B:", json.dumps(ab))
    for k in ("mom", "hibeta"):
        r = run_case(k)
        print("C:", json.dumps(r, default=str)[:600])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
