"""c17a(크레딧 위험 스위치) 테스트 — 순수 stdlib, 네트워크 불요(합성 패널).

- lookahead_guard: sig_credit / sig_spy200 무누출 + 누출 신호 검출(양방향).
- 규칙: 2종가 확인 상태기계, HYG/IEF > SMA → SPY, 아니면 BIL, 워밍업 현금.
- 카드 킬 판정 · 데이터 BLOCKED 경로(원장 미기록).
- 게이트 배선: 임시 원장으로 run_card 전체 경로(이웃 4 + center + 홀드아웃 1) + peek-once.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "experiments"))

import c16_alloc_engine as E  # noqa: E402
import c17a_credit_switch as C  # noqa: E402
from toss_trader import gate, research as R  # noqa: E402


def _bdays(n, start=date(2016, 1, 4)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _path(n, drift, amp=0.0, period=300, seed=0.0):
    out, p = [], 100.0
    for i in range(n):
        p *= 1.0 + drift + amp * math.sin(2 * math.pi * (i + seed) / period)
        out.append(p)
    return out


def _panel(n=2800):
    dates = _bdays(n)
    panel = {
        "SPY": _path(n, 0.0004, 0.004, 500),
        "HYG": _path(n, 0.0002, 0.003, 260, 30),
        "IEF": _path(n, 0.0001, 0.001, 600),
        "BIL": _path(n, 0.00008),
        "QQQ": _path(n, 0.0005, 0.005, 520),
        "SCHD": _path(n, 0.0003, 0.002, 400),
        "GLD": _path(n, 0.0002, 0.003, 350, 40),
    }
    return dates, panel


# ── 룩어헤드 ────────────────────────────────────────────────────────────────
def test_lookahead_guard_credit_clean():
    dates, panel = _panel(900)
    assert R.lookahead_guard(lambda p, d: C.sig_credit(p, d, n=50), panel, dates)
    assert R.lookahead_guard(lambda p, d: C.sig_credit(p, d, n=100), panel, dates)


def test_lookahead_guard_control_clean():
    dates, panel = _panel(900)
    assert R.lookahead_guard(C.sig_spy200, panel, dates)


def test_lookahead_guard_detects_leak():
    dates, panel = _panel(900)

    def leaky(p, d):                                  # 5일 뒤 HYG 가격 참조(미래 참조)
        h = p["HYG"]
        raw = [None if t + 5 >= len(d) else h[t + 5] > 1.3 * h[t] for t in range(len(d))]
        return C._targets(C.confirmed_switch(raw), "SPY", "BIL")

    with pytest.raises(R.LookaheadLeak):
        R.lookahead_guard(leaky, panel, dates)


# ── 규칙 ────────────────────────────────────────────────────────────────────
def test_confirmed_switch_needs_two_closes():
    raw = [None, True, False, True, True, False, True, False, False, False]
    st = C.confirmed_switch(raw)
    assert st == [None, None, None, None, True, True, True, True, False, False]


def test_sig_credit_direction_and_warmup():
    n = 200
    dates = _bdays(n)
    flat = [100.0] * n
    up = _path(n, 0.002)
    down = _path(n, -0.002)
    w_up = C.sig_credit({"HYG": up, "IEF": flat}, dates, n=50)
    w_dn = C.sig_credit({"HYG": down, "IEF": flat}, dates, n=50)
    assert all(x == {} for x in w_up[:50])           # 워밍업(SMA 49개 미만 + 확인 1일) 현금
    assert w_up[-1] == {"SPY": 1.0} and w_dn[-1] == {"BIL": 1.0}
    # 비율이 상대지표: IEF 가 같이 오르면 HYG 상승만으로는 위험온 아님
    w_rel = C.sig_credit({"HYG": up, "IEF": _path(n, 0.004)}, dates, n=50)
    assert w_rel[-1] == {"BIL": 1.0}


def test_card_kill_rule():
    c = {"mdd": -0.20, "cagr": 0.08, "sharpe": 0.7}
    assert C.card_kill({"mdd": -0.25, "cagr": 0.10, "sharpe": 0.9}, c)["kill"]      # MDD 악화
    assert C.card_kill({"mdd": -0.15, "cagr": 0.07, "sharpe": 0.6}, c)["kill"]      # CAGR·Sharpe 열위
    assert not C.card_kill({"mdd": -0.15, "cagr": 0.07, "sharpe": 0.8}, c)["kill"]  # 하나만 열위


def test_overlap():
    a = [None, True, True, False, False]
    b = [True, True, False, False, None]
    assert C.overlap(a, b, list(range(5))) == pytest.approx(2 / 3)


# ── 데이터 BLOCKED 경로 ────────────────────────────────────────────────────
def test_blocked_when_hyg_cache_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(C.hd, "_cache_path", lambda s: tmp_path / f"{s}.json")
    monkeypatch.setattr(C, "RESULTS_JSON", tmp_path / "r.json")
    monkeypatch.setattr(E, "LEDGER", str(tmp_path / "l.jsonl"))
    assert C.main(["--no-paperlab"]) == 3
    assert json.loads((tmp_path / "r.json").read_text())["verdict"] == "BLOCKED"
    assert not (tmp_path / "l.jsonl").exists()
    (tmp_path / "HYG.json").write_text(json.dumps({"source": "nasdaq", "rows": []}))
    ok, why = C.hyg_cache_ok()
    assert not ok and "nasdaq" in why


# ── 게이트 배선(임시 원장) ──────────────────────────────────────────────────
def test_run_card_end_to_end(tmp_path, monkeypatch):
    ledger = tmp_path / "l.jsonl"
    monkeypatch.setattr(E, "LEDGER", str(ledger))
    monkeypatch.setattr(E, "NEIGHBOR_GRID", C.NEIGHBOR_GRID)
    dates, panel = _panel()
    monkeypatch.setattr(E, "load_panel", lambda names, sens=False: (dates, {k: panel[k] for k in names}, {}))
    out = E.run_card("t_credit", C.sig_credit, C.BASE_PARAMS, "n", C.NAMES,
                     control_weights=C.avg_weights, rc_B=50, with_paperlab=False)
    res = out.pop("_res")
    assert out["verdict"] in ("PASS", "CONDITIONAL", "FAIL")
    assert sorted(v["param"] for v in out["plateau"]["neighbors"].values()) == [30, 40, 60, 100]
    assert len(ledger.read_text().splitlines()) == 6                 # 이웃4 + center + 홀드아웃1
    assert gate.already_peeked(str(ledger), "t_credit")
    cc = C.compare_control(dates, panel, res, 50)
    assert set(cc["holdout"]) >= {"strat", "control_spy200", "spy_bh", "kill", "state_overlap"}
    json.dumps(E.jsonable(cc))
