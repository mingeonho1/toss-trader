"""(c12s) hibeta_basket — "레버리지 ETF 없는 레버리지". Lane A PASS(c12s_hibeta_basket, 유일 PASS).

아이디어: 소액·무이력 한국 리테일은 규제상 TQQQ/QLD(해외 레버리지 ETP)를 못 살 수 있어(예탁금
₩1,000만+교육), 대신 **일반 고베타 단일주식**(소수점 매수 허용)으로 공격적(≈2x) 노출을 만든다.

결정(experiments/c12_hibeta.py decide_hibeta_basket, 파라미터 동결 topk=10/beta_win=252/min_price=$5,
use_filter=False=상시투자): 매월 첫 거래일에 유니버스 중 최소가 ≥$5 이고 252일 QQQ 베타를 추정할 수
있는 이름을 **베타 상위 10** 뽑아 동일가중. 그 달 내내 홀드/드리프트. 신호 종가 → 익일 종가 체결.

포워드 차이(생존편향 없음): 원본은 PIT(as-of) S&P500 멤버십을 썼지만, **포워드는 미래 편향이 없으므로**
"오늘의 S&P500 후보 ∩ 로컬 캐시" 유니버스를 그대로 쓴다(러너가 주입). 캐시는 대형·고유동 편중이라
진짜 초고베타 소형주는 대부분 없다 → 실현 베타가 목표(≈2)보다 낮고, 성과는 **상한(UPPER BOUND)** 으로
읽어야 한다(experiments 리포트의 커버리지 caveat 계승). 타이밍은 분기/월 경계를 인과적으로 잡아
월초(첫 거래일)에 리밸런스한다(원본 월말 신호의 포워드-안전 등가).
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from ..models import Candle
from ..paperlab import Strategy
from .hibeta_universe import HIBETA_CANDIDATES

BENCH = "QQQ"
TOPK = 10
BETA_WIN = 252
MIN_PRICE = 5.0
MIN_FRACTION = 0.8          # 베타 창의 최소 유효수익 비율(experiments beta_to_bench 규약)


def _beta_to_bench(stock: Sequence[Candle], qmap: Mapping, win: int) -> float | None:
    """252일 QQQ 대비 OLS 베타(cov/var). 공통 거래일의 마지막 win+1 종가로 추정. 부족/무분산이면 None."""
    pairs: list[tuple[float, float]] = []
    for c in stock:
        q = qmap.get(c.dt)
        if q and q > 0 and c.close > 0:
            pairs.append((c.close, q))
    if len(pairs) < 2:
        return None
    pairs = pairs[-(win + 1):]
    rs: list[float] = []
    rq: list[float] = []
    for i in range(1, len(pairs)):
        s0, q0 = pairs[i - 1]
        s1, q1 = pairs[i]
        if s0 > 0 and q0 > 0:
            rs.append(s1 / s0 - 1.0)
            rq.append(q1 / q0 - 1.0)
    if len(rq) < int(win * MIN_FRACTION):
        return None
    mb = sum(rq) / len(rq)
    ms = sum(rs) / len(rs)
    var = sum((x - mb) ** 2 for x in rq)
    if var <= 0:
        return None
    cov = sum((rs[i] - ms) * (rq[i] - mb) for i in range(len(rq)))
    return cov / var


def select_basket(history: Mapping[str, Sequence[Candle]], candidates: Sequence[str], *,
                  topk: int = TOPK, beta_win: int = BETA_WIN,
                  min_price: float = MIN_PRICE) -> dict[str, float]:
    """오늘 기준 고베타 상위 topk 동일가중 목표비중(하나도 없으면 현금)."""
    qh = history.get(BENCH) or []
    if len(qh) < beta_win + 1:
        return {}
    today = qh[-1].dt
    qmap = {c.dt: c.close for c in qh}
    scored: list[tuple[float, str]] = []
    for s in candidates:
        h = history.get(s) or []
        if not h or h[-1].dt != today or h[-1].close < min_price:
            continue
        b = _beta_to_bench(h, qmap, beta_win)
        if b is not None:
            scored.append((b, s))
    scored.sort(reverse=True)
    chosen = [s for _, s in scored[:topk]]
    if not chosen:
        return {}
    w = 1.0 / len(chosen)
    return {s: w for s in chosen}


STALE_SESSIONS = 3   # mom_top5_ndx 와 동일 기준


def _lag_sessions(ref: Sequence[Candle], last: Candle | None) -> int:
    """기준 히스토리(ref)에서 last 봉 이후 세션 수(봉 없음 = 무한)."""
    if last is None:
        return len(ref) + 1
    n = 0
    for c in reversed(ref):
        if c.dt <= last.dt:
            break
        n += 1
    return n


def _month(d) -> tuple[int, int]:
    return (d.year, d.month)


def stale_candidates(ref: Sequence[Candle], history: Mapping[str, Sequence[Candle]],
                     candidates: Sequence[str]) -> list[str]:
    """데이터는 있지만 마지막 봉이 ref(QQQ)보다 STALE_SESSIONS 넘게 뒤처진 후보(캐시 멈춤).

    선정 시점에 이 이유로 빠진 후보를 기록해 두고, 같은 달 안에서 하나라도 신선해지면(갭필) 다시
    고른다(감사 2026-12-12: 12-01 바스켓이 DELL·ANET 정체 가격으로 뽑혀 한 달 내내 유지 —
    PR #31 mom_top5_ndx 와 같은 결함). 1~3세션 늦은 봉은 기록하지 않는다 → 일상적 지연 봉이
    매일 재선정을 일으키지 않는다(월간 회전율 유지)."""
    return [s for s in candidates
            if history.get(s) and _lag_sessions(ref, history[s][-1]) > STALE_SESSIONS]


def needs_reselect(ref: Sequence[Candle], history: Mapping[str, Sequence[Candle]],
                   state: Mapping[str, Any], *, asof_key: str, stale_key: str) -> bool:
    """같은 달 재선정 조건: 구버전 상태(asof 없음) 또는 선정 때 정체였던 후보가 신선해짐."""
    if not state.get(asof_key):
        return True
    return any(history.get(s) and _lag_sessions(ref, history[s][-1]) <= STALE_SESSIONS
               for s in state.get(stale_key) or [])


def monthly_basket(history: Mapping[str, Sequence[Candle]], candidates: Sequence[str],
                   state: dict[str, Any], *, w_key: str = "last_weights",
                   m_key: str = "last_month") -> dict[str, float]:
    """월초(QQQ 기준 새 달 첫 거래일)에 고른 바스켓을 그 달 내내 고정(c12s/c13a 월간 리밸런스).

    결측 가드: 선택이 비면(종목 봉이 늦게 들어옴·워밍업) 직전 바스켓을 유지하고 달 표시를 갱신하지
    않아 다음 거래일에 다시 고른다(빈 바스켓 → 전량 현금 청산 방지).

    정체 가드: 같은 달이라도 보유 바스켓 종목의 마지막 봉이 QQQ보다 STALE_SESSIONS 넘게 뒤처지면
    (캐시 멈춤·거래정지) 다시 고른다 — 엔진은 목표 전 종목 당일가가 있어야 체결하므로 그대로 두면
    한 달 내내 미체결된다(감사 2026-12-01 R6 후속 (a)).

    정체 후보 가드: 선정 때 캐시 멈춤으로 빠진 후보가 그 달 안에 신선해지면 다시 고른다.
    ``{m_key}_asof`` 가 없는 구버전 상태는 한 번 다시 계산한다(감사 2026-12-12 B⑤).
    파라미터(topk/beta_win/min_price/월간)는 불변."""
    qh = history.get(BENCH) or []
    if qh:
        m_now = list(_month(qh[-1].dt))
        held = state.get(w_key) or {}
        asof_key, stale_key = f"{m_key}_asof", f"{m_key}_stale"
        stale = any(_lag_sessions(qh, (history.get(s) or [None])[-1]) > STALE_SESSIONS
                    for s in held)
        same_month = list(state.get(m_key) or ()) == m_now
        if (not same_month or stale
                or needs_reselect(qh, history, state, asof_key=asof_key, stale_key=stale_key)):
            sel = select_basket(history, candidates)
            if sel:
                state[w_key] = sel
                state[m_key] = m_now
                state[asof_key] = qh[-1].dt.isoformat()
                state[stale_key] = stale_candidates(qh, history, candidates)
    return dict(state.get(w_key) or {})


class HibetaBasket(Strategy):
    name = "hibeta_basket"
    fill_on = "close"

    def __init__(self, universe_names: Sequence[str] | None = None) -> None:
        cands = list(universe_names) if universe_names else list(HIBETA_CANDIDATES)
        # 벤치(QQQ)는 신호용으로만; 후보에서는 제외.
        self._candidates = [s for s in dict.fromkeys(cands) if s != BENCH]

    def universe(self) -> list[str]:
        return [BENCH] + list(self._candidates)

    def decide(self, history: Mapping[str, Sequence[Candle]], state: dict[str, Any]) -> dict[str, float]:
        return monthly_basket(history, self._candidates, state)
