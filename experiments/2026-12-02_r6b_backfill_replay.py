#!/usr/bin/env python3
"""R6-b — 정체 22종목 Yahoo 백필 후 hibeta 6종을 09-28..11-30 main 로직으로 재생 vs 장부.

사전등록: reports/2026-12-02_r6b_backfill_replay.md 상단(decider 2026-12-01 D3 그대로).
  판정: 6종 x 월초 3회(09-28, 10-01, 11-02) 바스켓 겹침 모두 >=8/10 AND 6종 |dz|<0.5
        -> "영향 작음" 확정, 아니면 "R3 결론 재개". dz = z(backfill 재생) - z(장부).

실운영 캐시/장부는 읽기만 한다. 필요한 캐시 파일을 임시 디렉터리 2벌(stale / backfill)로 복사하고,
backfill 사본의 정체 22종목만 Yahoo 전체 재페치로 교체한다. 비용 = PaperLab 기본 TossFeeSchedule
(장부와 동일). 원장 append·홀드아웃 없음(진단).

실행: .venv/bin/python experiments/2026-12-02_r6b_backfill_replay.py [--no-fetch]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
import time
from datetime import date
from pathlib import Path
from typing import Any, Iterable, Mapping

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "loop"))

LIVE_DATA = Path.home() / "github" / "toss-trader" / "data"
LIVE_CACHE = LIVE_DATA / "_hist_cache"
LIVE_BOOKS = LIVE_DATA / "paperlab"
EXPECT_FILE = ROOT / "docs" / "loop" / "backtest_expectations.json"
RESULTS_JSON = ROOT / "reports" / "2026-12-02_r6b_backfill_replay_results.json"
WORK = Path(tempfile.gettempdir()) / "toss_r6b_cache"

START = date(2026, 9, 28)
END = date(2026, 11, 30)
MONTH_STARTS = [date(2026, 9, 28), date(2026, 10, 1), date(2026, 11, 2)]
STALE22 = ["ABNB", "ALB", "ANET", "APP", "AXON", "CCL", "CRM", "CRWD", "DDOG", "DELL", "FSLR",
           "FTNT", "HOOD", "INTU", "NET", "NOW", "PANW", "PLTR", "PYPL", "SNOW", "UBER", "WDAY"]
STRATS = ["hibeta_basket", "simple_hibeta", "buffer_hibeta", "ftlt_hibeta",
          "ftlt_hibeta_psq", "holygrail_hibeta"]
OVERLAP_MIN = 8          # 사전등록(불변)
DZ_MAX = 0.5             # 사전등록(불변)
FETCH_SPACING = 1.6


# ── 순수 헬퍼(테스트 대상) ─────────────────────────────────────────────────────
def basket_overlap(a: Iterable[str], b: Iterable[str]) -> int:
    return len(set(a) & set(b))


def held_after(trades: Iterable[Mapping[str, Any]], upto: str, book: str = "unit",
               eps: float = 1e-9) -> set[str]:
    """trades.jsonl 행들로 ``upto``(ISO, 포함)까지의 보유 심볼 집합을 복원."""
    qty: dict[str, float] = {}
    for t in trades:
        if t.get("book") != book or str(t["dt"]) > upto:
            continue
        sgn = 1.0 if t["side"] == "BUY" else -1.0
        qty[t["symbol"]] = qty.get(t["symbol"], 0.0) + sgn * float(t["qty"])
    return {s for s, q in qty.items() if q > eps}


def verdict(overlaps: Mapping[str, Mapping[str, int]], dz: Mapping[str, float | None]) -> str:
    ok_ov = all(v >= OVERLAP_MIN for per in overlaps.values() for v in per.values())
    ok_dz = all(d is not None and abs(d) < DZ_MAX for d in dz.values())
    return "영향 작음 확정" if (ok_ov and ok_dz) else "R3 결론 재개"


# ── 데이터 준비 ───────────────────────────────────────────────────────────────
def _fname(sym: str) -> str:
    return f"{sym.replace('^', '_').replace('/', '_')}.json"


def needed_symbols() -> list[str]:
    from toss_trader.paperlab_strategies import build_roster
    from toss_trader.paperlab_strategies.hibeta_universe import HIBETA_CANDIDATES
    hib = [s for s in HIBETA_CANDIDATES if (LIVE_CACHE / _fname(s)).exists()]
    roster = [s for s in build_roster(hibeta_universe=hib) if s.name in STRATS]
    need = {"QQQ", "TQQQ"}
    for s in roster:
        need.update(s.universe())
    return sorted(x for x in need if (LIVE_CACHE / _fname(x)).exists())


def copy_cache(syms: list[str], dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    for s in syms:
        shutil.copy2(LIVE_CACHE / _fname(s), dst / _fname(s))


def backfill(dst: Path) -> dict[str, Any]:
    from toss_trader import histdata
    histdata.CACHE_DIR = dst
    out: dict[str, Any] = {}
    for i, s in enumerate(STALE22):
        old = json.loads((dst / _fname(s)).read_text(encoding="utf-8"))["rows"]
        old_close = {str(r["d"])[:10]: float(r["c"]) for r in old}
        if i:
            time.sleep(FETCH_SPACING)
        try:
            p = histdata.fetch_symbol(s, force=True, prefer="yahoo")
        except Exception as exc:  # noqa: BLE001 — 네트워크 경계
            out[s] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
            continue
        rows = p["rows"]
        # 정합성: 09-22 이전 공통일 raw 종가 비(분할/소스 불일치 탐지).
        common = [str(r["d"])[:10] for r in rows if str(r["d"])[:10] in old_close
                  and str(r["d"])[:10] >= "2026-06-01"]
        ratios = sorted(float(r["c"]) / old_close[str(r["d"])[:10]] for r in rows
                        if str(r["d"])[:10] in common and old_close[str(r["d"])[:10]] > 0)
        after = [r for r in rows if "2026-09-22" < str(r["d"])[:10] <= END.isoformat()]
        out[s] = {"ok": True, "source": p["source"], "n_rows": len(rows),
                  "first": str(rows[0]["d"])[:10], "last": str(rows[-1]["d"])[:10],
                  "n_new_bars_0923_1130": len(after),
                  "raw_close_ratio_vs_old_median": ratios[len(ratios) // 2] if ratios else None,
                  "n_common_check": len(ratios)}
    return out


# ── 재생 ──────────────────────────────────────────────────────────────────────
def replay(cache_dir: Path) -> dict[str, Any]:
    import paperlab_run as PR
    from toss_trader import histdata
    from toss_trader.paperlab import PaperLab
    histdata.CACHE_DIR = cache_dir
    PR.HIST_CACHE = cache_dir
    hib = PR._hibeta_cached()
    roster = [s for s in PR._build(None, None, hib) if s.name in STRATS]
    need = {"QQQ", "TQQQ"}
    for s in roster:
        need.update(s.universe())
    panel = PR._load_panel(sorted(need), offline=True)
    panel = {k: [c for c in v if c.dt <= END] for k, v in panel.items()}
    by_date = PR._by_date(panel)
    master = PR._master_dates(panel)
    fresh = sorted(s for s in hib if panel.get(s) and panel[s][-1].dt == END)
    out: dict[str, Any] = {"n_hibeta_cached": len(hib), "n_hibeta_fresh_at_end": len(fresh),
                           "strategies": {}}
    for strat in roster:
        key = "last_weights" if strat.name == "hibeta_basket" else "hib_basket"
        baskets: dict[str, list[str]] = {}
        orig = strat.decide

        def logged(history, state, _orig=orig, _key=key, _b=baskets):
            tw = _orig(history, state)
            _b[history["QQQ"][-1].dt.isoformat()] = sorted((state.get(_key) or {}).keys())
            return tw

        strat.decide = logged
        lab = PaperLab(strat)
        st = lab.run(lab.fresh_state(START), master, by_date)
        out["strategies"][strat.name] = {
            "equity": [[r[0], float(r[1])] for r in st["equity"]],
            "baskets": {d.isoformat(): baskets.get(d.isoformat()) for d in MONTH_STARTS},
            "last_date": st.get("last_date"),
        }
    return out


def ledger(name: str) -> dict[str, Any]:
    d = LIVE_BOOKS / name
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    trades = [json.loads(x) for x in (d / "trades.jsonl").read_text(encoding="utf-8").splitlines()
              if x.strip()]
    eq = [[r[0], float(r[1])] for r in st["equity"] if r[0] <= END.isoformat() and float(r[1]) > 0]
    return {"equity": eq, "trades": trades}


def zmetrics(curve: list[list], qqq: dict, tqqq: dict, exp: dict) -> dict[str, Any]:
    from daily_decision import compute_metrics
    m = compute_metrics([(str(a), float(b)) for a, b in curve], qqq, tqqq, exp)
    return {"n": m.n, "cum": m.cum, "excess_qqq": m.excess_qqq, "z": m.z}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true", help="기존 backfill 사본 재사용(재실행용)")
    args = ap.parse_args()

    syms = needed_symbols()
    stale_dir, bf_dir = WORK / "stale", WORK / "backfill"
    copy_cache(syms, stale_dir)
    res: dict[str, Any] = {"window": [START.isoformat(), END.isoformat()], "n_symbols_copied": len(syms),
                           "work_dir": str(WORK)}
    if args.no_fetch and (WORK / "fetch_log.json").exists():
        res["fetch"] = json.loads((WORK / "fetch_log.json").read_text(encoding="utf-8"))
    else:
        copy_cache(syms, bf_dir)
        res["fetch"] = backfill(bf_dir)
        (WORK / "fetch_log.json").write_text(json.dumps(res["fetch"], indent=2), encoding="utf-8")
    bad = {s: f for s, f in res["fetch"].items()
           if not f.get("ok") or f.get("last", "") < END.isoformat()}
    if bad:
        res["verdict"] = "BLOCKED"
        res["blocked"] = bad
        RESULTS_JSON.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
        print("BLOCKED:", json.dumps(bad, ensure_ascii=False)[:2000])
        return 1

    rep_stale = replay(stale_dir)
    rep_bf = replay(bf_dir)
    res["universe"] = {"stale": {k: rep_stale[k] for k in ("n_hibeta_cached", "n_hibeta_fresh_at_end")},
                       "backfill": {k: rep_bf[k] for k in ("n_hibeta_cached", "n_hibeta_fresh_at_end")}}

    expect = json.loads(EXPECT_FILE.read_text(encoding="utf-8")).get("strategies", {})
    qqq = dict((a, b) for a, b in ledger("qqq_bh")["equity"])
    tqqq = dict((a, b) for a, b in ledger("tqqq_bh")["equity"])
    per: dict[str, Any] = {}
    overlaps: dict[str, dict[str, int]] = {}
    dz: dict[str, float | None] = {}
    for n in STRATS:
        L = ledger(n)
        S, B = rep_stale["strategies"][n], rep_bf["strategies"][n]
        zl = zmetrics(L["equity"], qqq, tqqq, expect.get(n, {}))
        zs = zmetrics(S["equity"], qqq, tqqq, expect.get(n, {}))
        zb = zmetrics(B["equity"], qqq, tqqq, expect.get(n, {}))
        months: dict[str, Any] = {}
        for d in MONTH_STARTS:
            k = d.isoformat()
            lb, bb = S["baskets"][k] or [], B["baskets"][k] or []
            # 대리값 검증: 결정일 다음 세션(close 체결) 장부 unit 보유 단일주 ⊆ stale 바스켓?
            dates = [r[0] for r in L["equity"]]
            nxt = next((x for x in dates if x > k), None)
            held = sorted(held_after(L["trades"], nxt) - {"QQQ", "SHY", "BIL", "PSQ"}) if nxt else []
            months[k] = {"ledger_proxy_basket": lb, "backfill_basket": bb,
                         "overlap": basket_overlap(lb, bb),
                         "backfill_only": sorted(set(bb) - set(lb)),
                         "ledger_only": sorted(set(lb) - set(bb)),
                         "ledger_held_next_session": held, "fill_date": nxt,
                         "proxy_consistent": set(held) <= set(lb)}
        overlaps[n] = {k: v["overlap"] for k, v in months.items()}
        dz[n] = (zb["z"] - zl["z"]) if (zb["z"] is not None and zl["z"] is not None) else None
        per[n] = {"ledger": zl, "replay_stale": zs, "replay_backfill": zb, "dz": dz[n],
                  "dz_universe": (zb["z"] - zs["z"]) if zb["z"] is not None and zs["z"] is not None else None,
                  "dz_ledger_artifact": (zs["z"] - zl["z"]) if zs["z"] is not None and zl["z"] is not None else None,
                  "months": months, "replay_last": B["last_date"], "ledger_last": L["equity"][-1][0]}
    res["strategies"] = per
    res["verdict"] = verdict(overlaps, dz)
    RESULTS_JSON.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")

    print("universe:", res["universe"])
    for n, p in per.items():
        ov = "/".join(str(p["months"][d.isoformat()]["overlap"]) for d in MONTH_STARTS)
        pc = all(p["months"][d.isoformat()]["proxy_consistent"] for d in MONTH_STARTS)
        print(f"{n:18s} ov={ov} cum L={p['ledger']['cum']:+.2%} S={p['replay_stale']['cum']:+.2%} "
              f"B={p['replay_backfill']['cum']:+.2%} z L={p['ledger']['z']:+.3f} "
              f"S={p['replay_stale']['z']:+.3f} B={p['replay_backfill']['z']:+.3f} dz={p['dz']:+.3f} "
              f"proxy_ok={pc} last={p['replay_last']}/{p['ledger_last']}")
    for d in MONTH_STARTS:
        m = per["hibeta_basket"]["months"][d.isoformat()]
        print(d, "B-only", m["backfill_only"], "L-only", m["ledger_only"])
    print("VERDICT:", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
