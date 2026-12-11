"""NDX-100 단일종목 팩터 전략 공통 골격(월간 리밸런스·동일비중·정체/구멍 가드).

규약(hibeta_basket.monthly_basket 계승): QQQ 기준 새 달 첫 거래일에 ``select`` 로 바스켓을 고르고
그 달 내내 고정(드리프트). 보유 종목 캐시가 QQQ보다 STALE_SESSIONS 넘게 뒤처지면 재선택.
``select`` 가 None(데이터 부족·워밍업)이면 직전 바스켓 유지·달 표시 미갱신(다음 거래일 재시도),
``{}`` 이면 의도된 전량 현금(레포 현금 규약: 빈 목표비중 = 현금).
"""
from __future__ import annotations

from datetime import date
from typing import Any, Mapping, Sequence

from ..models import Candle
from ..paperlab import MAX_BAR_GAP_BDAYS, Strategy, bday_gap
from ._universes import NDX_100

BENCH = "QQQ"
STALE_SESSIONS = 3          # mom_top5_ndx/hibeta_basket 와 동일


def _lag_sessions(ref: Sequence[Candle], last: Candle | None) -> int:
    if last is None:
        return len(ref) + 1
    n = 0
    for c in reversed(ref):
        if c.dt <= last.dt:
            break
        n += 1
    return n


def clean_window(h: Sequence[Candle], n: int, today) -> list[Candle] | None:
    """오늘 봉이 있고 마지막 n+1 봉에 캐시 구멍(>MAX_BAR_GAP_BDAYS)·비양수 종가가 없으면 그 창."""
    if len(h) < n + 1 or h[-1].dt != today:
        return None
    win = list(h[-(n + 1):])
    if any(c.close <= 0 for c in win):
        return None
    if any(bday_gap(a.dt, b.dt) > MAX_BAR_GAP_BDAYS for a, b in zip(win, win[1:])):
        return None
    return win


def equal_top(scores: list[tuple[float, str]], k: int) -> dict[str, float] | None:
    """점수 내림차순 상위 k 동일비중. 후보 없음 → None(데이터 부족)."""
    if not scores:
        return None
    scores.sort(key=lambda x: (-x[0], x[1]))
    picks = [s for _, s in scores[:k]]
    return {s: 1.0 / len(picks) for s in picks}


class NdxMonthlyFactor(Strategy):
    """하위클래스는 ``name`` 과 ``select(history, candidates, today)`` 만 정의한다."""

    fill_on = "close"
    paper_start = date(2026, 12, 8)   # 편입일: 포워드 장부는 이 날부터(러너가 fresh_state 에 사용)

    def __init__(self, universe: Sequence[str] | None = None) -> None:
        cands = list(universe) if universe else list(NDX_100)
        self._candidates = [s for s in dict.fromkeys(cands) if s != BENCH]

    def universe(self) -> list[str]:
        return [BENCH] + list(self._candidates)

    def select(self, history: Mapping[str, Sequence[Candle]], candidates: Sequence[str],
               today) -> dict[str, float] | None:  # pragma: no cover - 추상
        raise NotImplementedError

    def decide(self, history: Mapping[str, Sequence[Candle]], state: dict[str, Any]) -> dict[str, float]:
        qh = history.get(BENCH) or []
        if not qh:
            return {}
        today = qh[-1].dt
        m_now = [today.year, today.month]
        held = state.get("weights") or {}
        stale = any(_lag_sessions(qh, (history.get(s) or [None])[-1]) > STALE_SESSIONS for s in held)
        # 정체 후보 가드(감사 2026-12-12 B⑤, PR #31 규약): 선정 때 캐시 멈춤으로 빠진 후보가
        # 같은 달 안에 신선해지면 재선정. selected_asof 없는 구버전 상태는 한 번 재계산.
        refresh = not state.get("selected_asof") or any(
            history.get(s) and _lag_sessions(qh, history[s][-1]) <= STALE_SESSIONS
            for s in state.get("stale_at_select") or [])
        if list(state.get("month") or ()) != m_now or stale or refresh:
            sel = self.select(history, self._candidates, today)
            if sel is not None:
                state["weights"] = sel
                state["month"] = m_now
                state["selected_asof"] = today.isoformat()
                state["stale_at_select"] = [
                    s for s in self._candidates
                    if history.get(s) and _lag_sessions(qh, history[s][-1]) > STALE_SESSIONS]
        return dict(state.get("weights") or {})
