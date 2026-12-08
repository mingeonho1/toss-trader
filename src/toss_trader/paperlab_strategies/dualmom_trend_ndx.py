"""dualmom_trend_ndx — 단일종목 듀얼 모멘텀(상대+절대 추세 필터), 월간 리밸런스.

출처: Antonacci, G. (2014). Dual Momentum Investing: An Innovative Strategy for Higher Returns with
Lower Risk. McGraw-Hill. (상대 모멘텀 = Jegadeesh & Titman 1993; 추세 필터 = Faber 2007
"A Quantitative Approach to Tactical Asset Allocation", Journal of Wealth Management 9(4).)

근거: 상대 모멘텀(횡단면 승자)에 절대 모멘텀/추세 필터를 겹쳐, 시장 하락 추세에서는 현금으로
빠져 모멘텀 크래시·장기 약세장 낙폭을 줄인다. 원전은 자산군 ETF용 — 여기서는 단일종목 응용(사전 고정).

규칙(파라미터 동결):
- 유니버스 NDX_100(현재 구성 근사) ∩ 캐시 → 백테스트 기대치는 **생존편향 상한(UPPER BOUND)**.
- QQQ 기준 매월 첫 거래일 신호: QQQ 종가 > QQQ 200일 SMA(오늘 포함 200종가)이면 126일 수익률
  (오늘 종가 / 126세션 전 종가 − 1) 상위 5 동일비중, 아니면 **전량 현금**(빈 목표비중 = 레포 현금 규약).
  QQQ 200봉 미만이면 결정 보류(직전 유지). 그 달 홀드, 신호 종가 → 익일 종가 체결.

알려진 실패 모드: 월 1회 필터라 급락 첫 달은 그대로 맞음(지연), V자 반등에서 현금 대기 → 회복 놓침
(휩소), 5종목 집중으로 개별주 이벤트 위험 큼, 모멘텀 크래시·혼잡(crowding), 생존편향 상한.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from ..models import Candle
from ._ndx_factor import BENCH, NdxMonthlyFactor, clean_window, equal_top

LOOKBACK = 126
SMA_WIN = 200
TOP_N = 5


def trend_on(qh: Sequence[Candle]) -> bool | None:
    """QQQ 종가 > 200일 SMA. 데이터 부족이면 None."""
    if len(qh) < SMA_WIN:
        return None
    sma = sum(c.close for c in qh[-SMA_WIN:]) / SMA_WIN
    return qh[-1].close > sma


class DualmomTrendNdx(NdxMonthlyFactor):
    name = "dualmom_trend_ndx"

    def select(self, history: Mapping[str, Sequence[Candle]], candidates: Sequence[str],
               today) -> dict[str, float] | None:
        on = trend_on(history.get(BENCH) or [])
        if on is None:
            return None
        if not on:
            return {}
        scores: list[tuple[float, str]] = []
        for s in candidates:
            win = clean_window(history.get(s) or [], LOOKBACK, today)
            if win is None:
                continue
            scores.append((win[-1].close / win[0].close - 1.0, s))
        return equal_top(scores, TOP_N)
