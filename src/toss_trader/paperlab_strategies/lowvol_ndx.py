"""lowvol_ndx — 저변동성 이상현상, NDX-100 중 126일 실현변동성 최저 10 동일비중, 월간 리밸런스.

출처: Ang, A., Hodrick, R. J., Xing, Y. & Zhang, X. (2006). "The Cross-Section of Volatility and
Expected Returns." Journal of Finance 61(1), 259–299.
Baker, M., Bradley, B. & Wurgler, J. (2011). "Benchmarks as Limits to Arbitrage: Understanding the
Low-Volatility Anomaly." Financial Analysts Journal 67(1), 40–54.

근거: 고변동 종목은 복권형 선호·벤치마크 추종 제약(레버리지 제한)으로 과대평가되어 위험 대비
수익이 낮고, 저변동 종목은 위험조정 기준 초과성과를 낸다. 목표는 QQQ 대비 낮은 낙폭·변동성.

규칙(파라미터 동결):
- 유니버스 NDX_100(현재 구성 근사) ∩ 캐시 → 백테스트 기대치는 **생존편향 상한(UPPER BOUND)**.
- 변동성 = 최근 126개 일간 로그수익(127봉, 오늘 포함)의 표본표준편차(연율화 불필요—순위만 사용).
- QQQ 기준 매월 첫 거래일 신호, 변동성 최저 10 동일비중, 그 달 홀드. 신호 종가 → 익일 종가 체결.

알려진 실패 모드: 강세·고베타 주도장(2020-2021, 2023 AI 랠리)에서 QQQ 대비 큰 언더퍼폼(벤치 대비
추적오차가 의도적으로 큼), 금리 상승기 방어주(필수소비재·유틸) 밸류에이션 압축, 저변동 팩터
혼잡(crowding)과 섹터 쏠림, 생존편향 상한.
"""
from __future__ import annotations

import math
from typing import Mapping, Sequence

from ..models import Candle
from ._ndx_factor import NdxMonthlyFactor, clean_window, equal_top

VOL_WIN = 126
TOP_N = 10


class LowvolNdx(NdxMonthlyFactor):
    name = "lowvol_ndx"

    def select(self, history: Mapping[str, Sequence[Candle]], candidates: Sequence[str],
               today) -> dict[str, float] | None:
        scores: list[tuple[float, str]] = []
        for s in candidates:
            win = clean_window(history.get(s) or [], VOL_WIN, today)
            if win is None:
                continue
            r = [math.log(win[i].close / win[i - 1].close) for i in range(1, len(win))]
            m = sum(r) / len(r)
            vol = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
            scores.append((-vol, s))                 # 낮은 변동성 = 높은 점수
        return equal_top(scores, TOP_N)
