#!/usr/bin/env python3
"""c17a — 크레딧 위험 스위치: HYG/IEF 비율 추세 → SPY 또는 BIL. Cycle 17, 레인 1.

사전등록: reports/cycle17_c17a_credit_switch.md 상단(결과 보기 전). 카드: docs/pipeline/candidates/2026-12-03_credit-risk-switch.md
규칙(동결): 종가 t 에서 R=HYG_adj/IEF_adj, raw_on(t) = R_t > SMA_n(R)_t (t 포함 n개 종가).
상태는 raw 가 2종가 연속 같은 값일 때만 그 값으로 전환(2일 확인). on → SPY 100%, off → BIL 100%.
체결 t+1 종가, 목표 불변이면 주문 없음. 중심 n=50, 이웃 n∈{30,40,60,100}(카드 변형 30/100 + ±20%).
대조군: SPY 200-SMA 스위치(같은 2일 확인·같은 엔진/비용). 카드 킬 기준은 대조군 대비(리포트 참조).
비용(주): fees.TossFeeSchedule(0.1%=10bp, ≤$10 매수 무료) + 반호가 1bp + 슬리피지 5bp. 25bp 는 스트레스 전용.
데이터: SPY→VONE, BIL→DTB3 합성(c16 엔진 프록시), IEF=Nasdaq 배당조정 캐시, HYG=**Yahoo adjclose 캐시 필수**.
HYG 배당조정 시계열이 캐시에 없으면 BLOCKED(원장 미기록) — 가격전용/상수배당 대체 금지(사전등록).
원장: gate_eval(run_splits/log_evaluation) → reports/trials_ledger.jsonl, 홀드아웃 peek-once.

재현: .venv/bin/python experiments/c17a_credit_switch.py [--no-ledger] [--no-paperlab]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))

import c16_alloc_engine as E  # noqa: E402
from toss_trader import histdata as hd  # noqa: E402

IDEA_ID = "c17a_credit_switch"
REPORT = ROOT / "reports" / "cycle17_c17a_credit_switch.md"
RESULTS_JSON = ROOT / "reports" / "c17a_credit_switch_results.json"
NAMES = ["SPY", "BIL", "HYG", "IEF"]
BASE_PARAMS = {"n": 50}
NEIGHBOR_GRID = (0.6, 0.8, 1.2, 2.0)        # → n = 30, 40, 60, 100
CONTROL_N = 200
CONFIRM = 2
OVERLAP_NO_INCREMENT = 0.85                 # 상태 일치율 ≥ 이 값이면 '대조군과 사실상 같은 신호'

E.PROXY.setdefault("HYG", ("HYG", None, "HYG Yahoo adjclose(배당조정)"))


def _sma_at(x, t: int, n: int) -> float:
    return sum(x[t - n + 1:t + 1]) / n


def confirmed_switch(raw: list[bool | None], confirm: int = CONFIRM) -> list[bool | None]:
    """raw[t] 가 confirm 종가 연속 같은 값이면 상태를 그 값으로, 아니면 직전 상태 유지(인과적)."""
    out: list[bool | None] = []
    state: bool | None = None
    for t in range(len(raw)):
        win = raw[max(0, t - confirm + 1):t + 1]
        if len(win) == confirm and win[0] is not None and all(v == win[0] for v in win):
            state = win[0]
        out.append(state)
    return out


def _targets(state: list[bool | None], on: str, off: str) -> list[dict]:
    return [{} if s is None else ({on: 1.0} if s else {off: 1.0}) for s in state]


def credit_state(panel, dates, n: int = 50) -> list[bool | None]:
    hyg, ief = panel["HYG"], panel["IEF"]
    r = [h / i for h, i in zip(hyg, ief)]
    raw = [None if t < n - 1 else r[t] > _sma_at(r, t, n) for t in range(len(dates))]
    return confirmed_switch(raw)


def spy_state(panel, dates, n: int = CONTROL_N) -> list[bool | None]:
    s = panel["SPY"]
    raw = [None if t < n - 1 else s[t] > _sma_at(s, t, n) for t in range(len(dates))]
    return confirmed_switch(raw)


def sig_credit(panel, dates, n: int = 50) -> list[dict]:
    """카드 신호: HYG/IEF > SMA_n (2종가 확인) → SPY, 아니면 BIL. 워밍업 전엔 {}(현금)."""
    return _targets(credit_state(panel, dates, n), "SPY", "BIL")


def sig_spy200(panel, dates, n: int = CONTROL_N) -> list[dict]:
    """대조군: SPY > SMA_n(SPY) (2종가 확인) → SPY, 아니면 BIL."""
    return _targets(spy_state(panel, dates, n), "SPY", "BIL")


def avg_weights(res) -> dict:
    """정적 대조: 평가창 평균 SPY 노출만큼 SPY + 나머지 BIL(월초 리밸)."""
    n = max(len(res.applied), 1)
    spy = sum(a.get("SPY", 0.0) for a in res.applied) / n
    return {"SPY": round(spy, 4), "BIL": round(1.0 - spy, 4)}


def card_kill(strat: dict, ctrl: dict) -> dict:
    """카드 킬: 대조군 대비 MDD 개선 없음 OR (CAGR 열위 AND 비용 후 Sharpe 열위)."""
    mdd_improved = strat["mdd"] > ctrl["mdd"]                   # MDD 는 음수 — 덜 깊으면 개선
    cagr_worse = strat["cagr"] < ctrl["cagr"]
    sharpe_worse = strat["sharpe"] < ctrl["sharpe"]
    return {"mdd_improved": mdd_improved, "cagr_worse": cagr_worse, "sharpe_worse": sharpe_worse,
            "kill": (not mdd_improved) or (cagr_worse and sharpe_worse)}


def overlap(a: list[bool | None], b: list[bool | None], idx: list[int]) -> float:
    pairs = [(a[i], b[i]) for i in idx if a[i] is not None and b[i] is not None]
    return sum(1 for x, y in pairs if x == y) / len(pairs) if pairs else float("nan")


def hyg_cache_ok() -> tuple[bool, str]:
    p = hd._cache_path("HYG")
    if not p.exists():
        return False, "HYG 캐시 없음(Yahoo 429 · Nasdaq 403 · Stooq 비CSV, 2026-12-03)"
    src = json.loads(p.read_text()).get("source")
    if src != "yahoo":
        return False, f"HYG 캐시 source={src} — 배당조정(adjclose) 아님"
    return True, "ok"


def compare_control(dates, panel, res, n_center: int) -> dict:
    """같은 엔진·비용으로 대조군(SPY 200-SMA) 실행 → 구간별 지표 + 카드 킬 + 신호 일치율."""
    s0 = E.idx_of(dates, E.EVAL_START)
    ctl = E.simulate(panel, dates, sig_spy200(panel, dates), s0=s0)
    spy_bh = E.simulate(panel, dates, E.const_targets(dates, {"SPY": 1.0}), s0=s0)
    cs, ss = credit_state(panel, dates, n_center), spy_state(panel, dates)
    hold_start = next(d for d in dates if d > E.DESIGN_END)
    keys = ("terminal", "cagr", "mdd", "vol", "sharpe", "calmar")
    out = {"switches_control": ctl.n_switch}
    for p, a, b in (("design", E.EVAL_START, E.DESIGN_END), ("holdout", hold_start, dates[-1]),
                    ("full", E.EVAL_START, dates[-1])):
        wm, wc, wsp = E.window(res, a, b), E.window(ctl, a, b), E.window(spy_bh, a, b)
        idx = [i for i, d in enumerate(dates) if a <= d <= b]
        out[p] = {"strat": {k: wm[k] for k in keys}, "control_spy200": {k: wc[k] for k in keys},
                  "spy_bh": {k: wsp[k] for k in keys},
                  "kill": card_kill(wm, wc), "state_overlap": overlap(cs, ss, idx),
                  "risk_on_share": sum(1 for i in idx if cs[i]) / len(idx)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--no-paperlab", action="store_true")
    args = ap.parse_args(argv)
    ok, why = hyg_cache_ok()
    if not ok:
        RESULTS_JSON.write_text(json.dumps({"idea_id": IDEA_ID, "verdict": "BLOCKED", "reason": why,
                                            "ledger_rows_appended": 0}, ensure_ascii=False, indent=1),
                                encoding="utf-8")
        print(f"{IDEA_ID}: BLOCKED — {why} (원장 미기록)")
        return 3
    E.NEIGHBOR_GRID = NEIGHBOR_GRID
    out = E.run_card(IDEA_ID, sig_credit, BASE_PARAMS, "n", NAMES, control_weights=avg_weights,
                     do_log=not args.no_ledger, with_paperlab=not args.no_paperlab)
    res = out.pop("_res")
    dates, panel, _ = E.load_panel(NAMES + ["QQQ", "SCHD", "GLD"])
    out["vs_control"] = cc = compare_control(dates, panel, res, BASE_PARAMS["n"])
    h = cc["holdout"]
    card_fail = h["kill"]["kill"]
    out["card_verdict"] = "FAIL" if (card_fail or out["verdict"] == "FAIL") else out["verdict"]
    extra = ["\n### 대조군(SPY 200-SMA 스위치, 같은 2일 확인·엔진·비용) · 카드 킬 기준\n",
             "| 구간 | 전략 CAGR | 대조 CAGR | SPY B&H CAGR | 전략 MDD | 대조 MDD | SPY MDD | 전략 Sharpe | 대조 Sharpe | "
             "상태 일치율 | 위험온 비중 | 킬 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for p in ("design", "holdout", "full"):
        r = cc[p]
        s, c, b = r["strat"], r["control_spy200"], r["spy_bh"]
        extra.append(f"| {p} | {E.fmt_pct(s['cagr'])} | {E.fmt_pct(c['cagr'])} | {E.fmt_pct(b['cagr'])} | "
                     f"{E.fmt_pct(s['mdd'])} | {E.fmt_pct(c['mdd'])} | {E.fmt_pct(b['mdd'])} | {E.fmt(s['sharpe'])} | "
                     f"{E.fmt(c['sharpe'])} | {E.fmt(r['state_overlap'])} | {E.fmt(r['risk_on_share'])} | {r['kill']['kill']} |")
    extra.append(f"\n대조군 전환 {cc['switches_control']}회. 카드 판정(게이트 ∧ 킬): **{out['card_verdict']}**.")
    RESULTS_JSON.write_text(json.dumps(E.jsonable(out), ensure_ascii=False, indent=1), encoding="utf-8")
    E.write_report(REPORT, E.render_results(out, extra))
    print(f"{IDEA_ID}: gate={out['verdict']} card={out['card_verdict']} switches={out['switches']} "
          f"hold kill={card_fail} overlap={h['state_overlap']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
