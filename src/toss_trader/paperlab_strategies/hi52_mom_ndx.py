"""hi52_mom_ndx — 52주 신고가 근접도 모멘텀, NDX-100 상위 10 동일비중, 월간 리밸런스.

출처: George, T. J. & Hwang, C.-Y. (2004). "The 52-Week High and Momentum Investing."
Journal of Finance 59(5), 2145–2176.

근거: 투자자는 52주 고가를 기준점(anchor)으로 삼아 신고가 근처 종목의 호재를 과소반응한다 →
고가 근접 종목이 이후에도 초과수익. 저자들은 이 지표가 과거수익 모멘텀(Jegadeesh-Titman)의
예측력 대부분을 흡수하고 장기 반전이 약하다고 보고했다.

규칙(파라미터 동결, 사후조정 금지):
- 유니버스: NDX_100(현재 2026 구성 근사) ∩ 캐시. PIT 나스닥100 멤버십이 레포에 없다(data/pit 는
  S&P500 전용) → **백테스트 기대치는 생존편향 상한(UPPER BOUND)**. 포워드 페이퍼는 미래편향 없음.
- 점수 = 오늘 종가 / 최근 252세션(오늘 포함) 최고 **종가**. 고가(high) 대신 조정종가를 써 배당/분할
  조정 불일치를 피한다(원논문은 일중 고가 기준 — 의도된 근사).
- QQQ 기준 매월 첫 거래일 신호, 점수 상위 10 동일비중, 그 달 홀드(드리프트). 신호 종가 → 익일 종가 체결.
- 253봉 미만·창 안 캐시 구멍(>5영업일)·오늘 봉 없는 종목은 후보 제외.

알려진 실패 모드: 급반등장(2009·2020-04, 2022-11~2023-01 같은 낙폭주 주도 랠리)에서 모멘텀 크래시,
모멘텀 팩터 혼잡(crowding)에 따른 동시 청산, 고가 근접주의 섹터 쏠림(대형 기술주 집중),
생존편향(현재 구성종목 사용) — 백테스트 성과 과대 가능.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from ..models import Candle
from ._ndx_factor import NdxMonthlyFactor, clean_window, equal_top

LOOKBACK = 252
TOP_N = 10


class Hi52MomNdx(NdxMonthlyFactor):
    name = "hi52_mom_ndx"

    def select(self, history: Mapping[str, Sequence[Candle]], candidates: Sequence[str],
               today) -> dict[str, float] | None:
        scores: list[tuple[float, str]] = []
        for s in candidates:
            win = clean_window(history.get(s) or [], LOOKBACK, today)
            if win is None:
                continue
            hi = max(c.close for c in win[1:])        # 오늘 포함 최근 252세션
            scores.append((win[-1].close / hi, s))
        return equal_top(scores, TOP_N)
