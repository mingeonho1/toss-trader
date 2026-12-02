#!/usr/bin/env python3
"""감사: 페이퍼 랩 장부 비용·n 산식·정체 마크 (2026-12-03, LLM audit 요청 11-30..12-02 통합).

읽기 전용: origin/paper-log 의 state/paperlab/*/state.json (git show), 라이브 캐시
~/github/toss-trader/data/_hist_cache (INTC 등 마지막 봉). src/ 의 TossFeeSchedule 로 거래별 수수료 재계산.

A) 거래별 수수료 재계산(단일 주문 order_fee / 오버나이트 매수 plan_split) vs 장부 fee, ≤$10 매수 무료,
   매도 = 0.1% 절사 + SEC/TAF 각 최소 $0.01, 매도 fee ≥ $0.02.
B) 현금 항등식: start + 기여 − Σ(매수 노셔널+fee) + Σ(매도 노셔널−fee) == 장부 cash (중복 차감 검사).
   총손익 = 최종 에쿼티 − start − 기여 + Σfee (비용 전), 순손익 = 최종 − start − 기여.
C) z 재계산(daily_decision.compute_metrics) · fee 를 되돌린 '비용 전' 곡선의 z · n−1 산식 z.
D) 장부 last_date / 에쿼티 행 수 / 세션 달력(09-28..12-02, 11-26 휴장) / 보유·pending 심볼 캐시 정체.
E) mom_top5_ndx pending 심볼 캐시 마지막 봉.
실행: .venv/bin/python experiments/audit_ledger_costs.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from toss_trader.fees import TossFeeSchedule  # noqa: E402

spec = importlib.util.spec_from_file_location("dd", ROOT / "scripts" / "loop" / "daily_decision.py")
dd = importlib.util.module_from_spec(spec)
sys.modules["dd"] = dd
spec.loader.exec_module(dd)

REF = "origin/paper-log"
CACHE = Path.home() / "github" / "toss-trader" / "data" / "_hist_cache"
FEES = TossFeeSchedule()
OVERNIGHT = {"overnight_qqq", "overnight_tqqq"}
HOLIDAYS = {date(2026, 11, 26)}           # NYSE 2026: Thanksgiving. 11-27 = 조기폐장(거래일)
TOL = 0.005


def git_show(path: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{REF}:{path}"],
                          capture_output=True, text=True, check=True).stdout


def names() -> list[str]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", f"{REF}:state/paperlab"],
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted(out)


def sessions(a: date, b: date) -> list[date]:
    out, d = [], a
    while d <= b:
        if d.weekday() < 5 and d not in HOLIDAYS:
            out.append(d)
        d += timedelta(days=1)
    return out


def _dates_in(obj) -> list[str]:
    """캐시 JSON 구조에 독립적으로 YYYY-MM-DD 문자열을 수집."""
    out: list[str] = []
    stack = [obj]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            stack.extend(x.values())
        elif isinstance(x, list):
            stack.extend(x)
        elif isinstance(x, str) and len(x) >= 10 and x[4] == "-" and x[7] == "-" and x[:4].isdigit():
            out.append(x[:10])
    return out


def cache_last(sym: str) -> str | None:
    p = CACHE / f"{sym.replace('^', '_').replace('/', '_')}.json"
    if not p.exists():
        return None
    ds = _dates_in(json.loads(p.read_text(encoding="utf-8")))
    return max(ds) if ds else None


def expected_fee(name: str, f: dict) -> float:
    notional = f["qty"] * f["price"]
    if f["side"] == "BUY":
        if name in OVERNIGHT:
            return FEES.plan_split("BUY", notional, f["price"]).total_fee
        return FEES.order_fee("BUY", notional)
    return FEES.order_fee("SELL", notional, f["qty"])


def audit_book(name: str, st: dict, book: str) -> dict:
    b = st[book]
    start = float(b["start"])
    contrib = float(st.get("real_contributed", 0.0) or 0.0) if book == "real" else 0.0
    cash = start + contrib
    n_buy = n_sell = 0
    mism = []
    buy_small_charged = 0
    buy_small = 0
    sell_lt_min = 0
    sell_reg = 0.0
    fee_buy = fee_sell = 0.0
    realized = 0.0
    for f in b["fills"]:
        notional = f["qty"] * f["price"]
        exp = expected_fee(name, f)
        if abs(exp - f["fee"]) > TOL:
            mism.append((f["dt"], f["side"], f["symbol"], round(notional, 2), f["fee"], round(exp, 2)))
        if f["side"] == "BUY":
            n_buy += 1
            fee_buy += f["fee"]
            cash -= notional + f["fee"]
            if notional <= 10.0:
                buy_small += 1
                if f["fee"] > 0:
                    buy_small_charged += 1
        else:
            n_sell += 1
            fee_sell += f["fee"]
            cash += notional - f["fee"]
            realized += f["realized"]
            br = FEES.order_fee_breakdown("SELL", notional, f["qty"])
            sell_reg += br.sec_fee + br.taf
            if f["fee"] < 0.02 - 1e-9:
                sell_lt_min += 1
    eq_rows = st.get("equity") or []
    idx = 1 if book == "unit" else 2
    final = float(eq_rows[-1][idx]) if eq_rows else start
    fees = fee_buy + fee_sell
    return {"start": start, "contrib": contrib, "n_buy": n_buy, "n_sell": n_sell,
            "fee_buy": fee_buy, "fee_sell": fee_sell, "fee_total": fees, "sell_reg": sell_reg,
            "fee_mismatch": mism, "buy_le10": buy_small, "buy_le10_charged": buy_small_charged,
            "sell_fee_lt_0.02": sell_lt_min,
            "cash_ledger": float(b["cash"]), "cash_recomputed": cash,
            "cash_diff": float(b["cash"]) - cash,
            "final_equity": final, "net_pnl": final - start - contrib,
            "gross_pnl": final - start - contrib + fees,
            "cost_drag_pct_of_start": fees / start, "realized_gross": realized}


def gross_curve(st: dict) -> list[tuple[str, float]]:
    """비용 전 근사 곡선: 각 날짜까지 누적 fee 를 되돌림(복리 효과 무시, 상한 근사)."""
    cum: dict[str, float] = {}
    for f in st["unit"]["fills"]:
        cum[f["dt"]] = cum.get(f["dt"], 0.0) + f["fee"]
    out, run = [], 0.0
    for r in st.get("equity") or []:
        run += cum.get(r[0], 0.0)
        out.append((r[0], float(r[1]) + run))
    return out


def z_variants(curve, qqq, tqqq, exp) -> dict:
    m = dd.compute_metrics(curve, qqq, tqqq, exp)
    z_nm1 = None
    tvol = float(exp.get("tracking_vol_annual", 0.0))
    if m.excess_qqq is not None and tvol > 0 and len(curve) >= 2:
        k = (len(curve) - 1) / dd.TRADING_DAYS
        z_nm1 = (m.excess_qqq - float(exp.get("exp_annual_log_excess_vs_qqq", 0.0)) * k) / (tvol * math.sqrt(k))
    return {"n": m.n, "z": m.z, "z_n_minus_1": z_nm1, "excess": m.excess_qqq}


def main() -> int:
    expect = json.loads((ROOT / "docs" / "loop" / "backtest_expectations.json").read_text())["strategies"]
    states = {n: json.loads(git_show(f"state/paperlab/{n}/state.json")) for n in names()}
    unit_curves = {n: [(r[0], float(r[1])) for r in s.get("equity") or []] for n, s in states.items()}
    gross = {n: gross_curve(s) for n, s in states.items()}
    qqq, tqqq = dict(unit_curves["qqq_bh"]), dict(unit_curves["tqqq_bh"])
    qqq_g, tqqq_g = dict(gross["qqq_bh"]), dict(gross["tqqq_bh"])
    cal = sessions(date(2026, 9, 28), date(2026, 12, 2))
    cal_iso = [d.isoformat() for d in cal]

    res: dict = {"calendar_sessions_0928_1202": len(cal), "strategies": {}}
    for n, st in states.items():
        exp = expect.get(n, {})
        zn = z_variants(unit_curves[n], qqq, tqqq, exp)
        zg = z_variants(gross[n], qqq_g, tqqq_g, exp)
        dates = [r[0] for r in st.get("equity") or []]
        held = set(st["unit"]["positions"]) | set(st["real"]["positions"]) | set(st.get("pending") or {})
        res["strategies"][n] = {
            "last_date": st.get("last_date"), "equity_rows": len(dates),
            "dates_eq_calendar": dates == cal_iso,
            "missing_vs_calendar": sorted(set(cal_iso) - set(dates)),
            "extra_vs_calendar": sorted(set(dates) - set(cal_iso)),
            "unit": audit_book(n, st, "unit"), "real": audit_book(n, st, "real"),
            "z_net": zn, "z_gross_approx": zg,
            "z_shift_from_costs": (zg["z"] - zn["z"]) if (zg["z"] is not None and zn["z"] is not None) else None,
            "held_or_pending": {s: cache_last(s) for s in sorted(held)},
            "pending": st.get("pending"),
        }
    out = ROOT / "reports" / "audits" / "2026-12-03_ledger-cost-audit.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")

    print(f"calendar sessions 09-28..12-02 = {len(cal)}")
    hdr = ("name", "last", "rows", "cal=", "u_fee", "u_drag%", "u_gross", "u_net", "u_mis", "u_cashD",
           "r_fee", "r_drag%", "r_mis", "r_cashD", "b<=10chg", "s<.02", "z", "z_gross", "z_n-1")
    print(" | ".join(hdr))
    for n, r in res["strategies"].items():
        u, rr = r["unit"], r["real"]

        def f(x):
            return "NA" if x is None else f"{x:+.2f}"
        print(" | ".join(map(str, (
            n, r["last_date"], r["equity_rows"], r["dates_eq_calendar"],
            f"{u['fee_total']:.2f}", f"{100*u['cost_drag_pct_of_start']:.2f}",
            f"{u['gross_pnl']:+.2f}", f"{u['net_pnl']:+.2f}", len(u["fee_mismatch"]), f"{u['cash_diff']:+.1e}",
            f"{rr['fee_total']:.2f}", f"{100*rr['fee_total']/(rr['start']+rr['contrib']):.2f}",
            len(rr["fee_mismatch"]), f"{rr['cash_diff']:+.1e}",
            u["buy_le10_charged"] + rr["buy_le10_charged"], u["sell_fee_lt_0.02"] + rr["sell_fee_lt_0.02"],
            f(r["z_net"]["z"]), f(r["z_gross_approx"]["z"]), f(r["z_net"]["z_n_minus_1"])))))
        for bk in ("unit", "real"):
            for m in r[bk]["fee_mismatch"][:5]:
                print("   MISMATCH", bk, m)
        if r["missing_vs_calendar"] or r["extra_vs_calendar"]:
            print("   cal diff", r["missing_vs_calendar"], r["extra_vs_calendar"])
        stale = {s: d for s, d in r["held_or_pending"].items() if d is not None and d < "2026-12-02"}
        if stale:
            print("   STALE held/pending:", stale)
    tot_buy_le10 = sum(r[b]["buy_le10"] for r in res["strategies"].values() for b in ("unit", "real"))
    tot_fills = sum(r[b]["n_buy"] + r[b]["n_sell"] for r in res["strategies"].values() for b in ("unit", "real"))
    print("fills total:", tot_fills, " buys <=$10 total:", tot_buy_le10)
    print("mom pending:", res["strategies"]["mom_top5_ndx"]["held_or_pending"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
