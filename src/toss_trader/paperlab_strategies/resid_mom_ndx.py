"""resid_mom_ndx — 잔차 모멘텀(QQQ 1팩터), NDX-100 상위 10 동일비중, 월간 리밸런스.

출처: Blitz, D., Huij, J. & Martens, M. (2011). "Residual Momentum."
Journal of Empirical Finance 18(3), 506–521.

근거: 총수익 모멘텀은 시변 팩터 노출(시장 베타)을 함께 사서, 시장 반전 시 크래시가 난다.
팩터 회귀 잔차로 순위를 매기면 종목 고유 모멘텀만 남아 변동성이 약 절반, 위험조정 성과가 개선된다.
원논문은 Fama-French 3팩터·36개월 회귀 + 12-1개월 잔차 합/표준편차. 여기서는 **QQQ 단일팩터·일간**으로
단순화(사전 고정): 최근 252세션 창에서 최근 21세션을 제외한 231개 일간수익으로
r_i = a + b·r_QQQ + ε 를 OLS 로 β 추정, 잔차 e = r_i − β·r_QQQ(절편 포함: 같은 창 OLS 잔차는 합이 항상 0
이라 순위가 퇴화하므로 α 를 잔차에 남긴다), 점수 = sum(e)/std(e).

규칙(파라미터 동결):
- 유니버스 NDX_100(현재 구성 근사) ∩ 캐시 → 백테스트 기대치는 **생존편향 상한(UPPER BOUND)**.
- 종목·QQQ 공통 거래일 기준, 종목 최근 253봉(오늘 포함) 창이 깨끗해야(구멍·결측 없음) 후보.
- QQQ 기준 매월 첫 거래일 신호, 점수 상위 10 동일비중, 그 달 홀드. 신호 종가 → 익일 종가 체결.

알려진 실패 모드: 모멘텀 계열 공통의 급반등장 크래시(완화되지만 제거되진 않음), 1팩터 단순화로
섹터/스타일 노출이 잔차에 남음(대형 기술주 쏠림), 혼잡(crowding), 생존편향 상한.
"""
from __future__ import annotations

import math
from typing import Mapping, Sequence

from ..models import Candle
from ._ndx_factor import BENCH, NdxMonthlyFactor, clean_window, equal_top

LOOKBACK = 252
SKIP = 21
TOP_N = 10


def residual_score(stock: Sequence[float], bench: Sequence[float]) -> float | None:
    """같은 길이 일간수익 벡터 → e=r−β·r_b 의 sum(e)/std(e). 무분산이면 None."""
    n = len(stock)
    if n < 3 or n != len(bench):
        return None
    mb = sum(bench) / n
    ms = sum(stock) / n
    var = sum((x - mb) ** 2 for x in bench)
    if var <= 0:
        return None
    beta = sum((stock[i] - ms) * (bench[i] - mb) for i in range(n)) / var
    e = [stock[i] - beta * bench[i] for i in range(n)]
    me = sum(e) / n
    sd = math.sqrt(sum((x - me) ** 2 for x in e) / (n - 1))
    if sd <= 0:
        return None
    return sum(e) / sd


class ResidMomNdx(NdxMonthlyFactor):
    name = "resid_mom_ndx"

    def select(self, history: Mapping[str, Sequence[Candle]], candidates: Sequence[str],
               today) -> dict[str, float] | None:
        qmap = {c.dt: c.close for c in history.get(BENCH) or []}
        scores: list[tuple[float, str]] = []
        for s in candidates:
            win = clean_window(history.get(s) or [], LOOKBACK, today)
            if win is None:
                continue
            est = win[: LOOKBACK + 1 - SKIP]          # 최근 21세션 제외
            if any(qmap.get(c.dt, 0) <= 0 for c in est):
                continue
            rs = [est[i].close / est[i - 1].close - 1.0 for i in range(1, len(est))]
            rq = [qmap[est[i].dt] / qmap[est[i - 1].dt] - 1.0 for i in range(1, len(est))]
            sc = residual_score(rs, rq)
            if sc is not None:
                scores.append((sc, s))
        return equal_top(scores, TOP_N)
