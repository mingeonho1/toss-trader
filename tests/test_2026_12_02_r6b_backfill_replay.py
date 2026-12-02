"""R6-b 재생 진단의 순수 헬퍼(겹침·보유 복원·사전등록 판정) 검사. 네트워크 없음."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parent.parent / "experiments" / "2026-12-02_r6b_backfill_replay.py"
_spec = importlib.util.spec_from_file_location("r6b_replay", _P)
r6b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r6b)


def test_basket_overlap():
    assert r6b.basket_overlap(["A", "B", "C"], ["B", "C", "D"]) == 2
    assert r6b.basket_overlap([], ["A"]) == 0


def test_held_after_reconstructs_positions_up_to_date():
    trades = [
        {"book": "unit", "dt": "2026-09-29", "symbol": "MU", "side": "BUY", "qty": 1.0},
        {"book": "unit", "dt": "2026-09-29", "symbol": "AMD", "side": "BUY", "qty": 2.0},
        {"book": "real", "dt": "2026-09-29", "symbol": "NVDA", "side": "BUY", "qty": 1.0},
        {"book": "unit", "dt": "2026-10-02", "symbol": "MU", "side": "SELL", "qty": 1.0},
        {"book": "unit", "dt": "2026-10-02", "symbol": "HOOD", "side": "BUY", "qty": 1.0},
    ]
    assert r6b.held_after(trades, "2026-09-29") == {"MU", "AMD"}
    assert r6b.held_after(trades, "2026-10-02") == {"AMD", "HOOD"}   # 미래 행 무시 + 전량 매도 제외


def test_verdict_thresholds_are_preregistered():
    ok = {"s": {"a": 8, "b": 10, "c": 9}}
    assert r6b.verdict(ok, {"s": 0.49}) == "영향 작음 확정"
    assert r6b.verdict(ok, {"s": -0.5}) == "R3 결론 재개"          # |dz|<0.5 엄격
    assert r6b.verdict({"s": {"a": 7}}, {"s": 0.0}) == "R3 결론 재개"
    assert r6b.verdict(ok, {"s": None}) == "R3 결론 재개"
    assert (r6b.OVERLAP_MIN, r6b.DZ_MAX) == (8, 0.5)
