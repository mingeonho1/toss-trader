"""paperlab NDX-100 단일종목 팩터 4종(hi52/resid/lowvol/dualmom_trend) 회귀 테스트.

합성 데이터로 종목 선택·월초 리밸런스 타이밍·추세 OFF→현금·로스터 편입을 검증. 표준 라이브러리만.
"""
from __future__ import annotations

import math
import random
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from toss_trader.models import Candle  # noqa: E402
from toss_trader.paperlab_strategies import build_roster  # noqa: E402
from toss_trader.paperlab_strategies import dualmom_trend_ndx as DM  # noqa: E402
from toss_trader.paperlab_strategies import hi52_mom_ndx as HI  # noqa: E402
from toss_trader.paperlab_strategies import lowvol_ndx as LV  # noqa: E402
from toss_trader.paperlab_strategies import resid_mom_ndx as RM  # noqa: E402

NAMES = ["hi52_mom_ndx", "resid_mom_ndx", "lowvol_ndx", "dualmom_trend_ndx"]


def _bizdays(start: date, n: int) -> list[date]:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _hist(dates, closes: dict[str, list[float]], upto: int | None = None):
    upto = len(dates) if upto is None else upto
    return {s: [Candle(s, dates[t], c[t], c[t], c[t], c[t], 1e6) for t in range(upto)]
            for s, c in closes.items()}


def _path(rets: list[float], p0: float = 100.0) -> list[float]:
    out = [p0]
    for r in rets[1:]:
        out.append(out[-1] * (1.0 + r))
    return out


N = 300
DATES = _bizdays(date(2020, 1, 1), N)


def _qqq(drift=0.0005, seed=1):
    rng = random.Random(seed)
    return [0.0] + [drift + rng.gauss(0, 0.01) for _ in range(N - 1)]


class Hi52Test(unittest.TestCase):
    def test_picks_names_near_high(self):
        rng = random.Random(2)
        closes = {"QQQ": _path(_qqq())}
        # NEAR*: 단조 상승(오늘이 고점), FAR*: 고점 후 30% 하락.
        for i in range(12):
            closes[f"NEAR{i}"] = _path([0.0] + [0.001 + rng.gauss(0, 0.0005) for _ in range(N - 1)])
            far = _path([0.0] + [0.002] * (N - 1))
            closes[f"FAR{i}"] = far[:-50] + [far[N - 51] * 0.7] * 50
        s = HI.Hi52MomNdx(list(closes))
        w = s.decide(_hist(DATES, closes), {})
        self.assertEqual(len(w), HI.TOP_N)
        self.assertTrue(all(k.startswith("NEAR") for k in w))
        self.assertAlmostEqual(sum(w.values()), 1.0)

    def test_insufficient_history_is_none(self):
        closes = {"QQQ": _path(_qqq()), "A": _path([0.0] * N)}
        self.assertIsNone(HI.Hi52MomNdx(["A"]).select(_hist(DATES, closes, upto=100), ["A"],
                                                      DATES[99]))


class ResidTest(unittest.TestCase):
    def test_residual_score_ranks_alpha_not_beta(self):
        rq = _qqq(seed=3)
        rng = random.Random(4)
        closes = {"QQQ": _path(rq)}
        # HIBETA*: 베타 2, 알파 0 (총수익은 크지만 잔차 모멘텀 없음). ALPHA*: 베타 0.5 + 양의 알파.
        for i in range(12):
            closes[f"HIBETA{i}"] = _path([2.0 * r + rng.gauss(0, 0.004) for r in rq])
            closes[f"ALPHA{i}"] = _path([0.5 * r + 0.002 + rng.gauss(0, 0.004) for r in rq])
        w = RM.ResidMomNdx(list(closes)).decide(_hist(DATES, closes), {})
        self.assertEqual(len(w), RM.TOP_N)
        self.assertTrue(all(k.startswith("ALPHA") for k in w))

    def test_skip_window_excluded(self):
        # 최근 21세션만 폭등한 종목은 점수에 반영되지 않아야 한다(스킵).
        rq = _qqq(seed=5)
        rng = random.Random(6)
        base = [0.5 * r + rng.gauss(0, 0.004) for r in rq]
        late = base[:-21] + [0.05] * 21
        h1 = _hist(DATES, {"QQQ": _path(rq), "X": _path(base)})
        h2 = _hist(DATES, {"QQQ": _path(rq), "X": _path(late)})
        s = RM.ResidMomNdx(["X"])
        self.assertEqual(s.select(h1, ["X"], DATES[-1]), s.select(h2, ["X"], DATES[-1]))

    def test_residual_score_math(self):
        b = [0.01, -0.02, 0.015, 0.0, -0.005, 0.02]
        self.assertIsNone(RM.residual_score([2 * x for x in b], [0.0] * 6))
        e = [0.001, -0.002, 0.003, -0.001, 0.002, 0.0]
        sc = RM.residual_score([1.5 * x + 0.0001 + e[i] for i, x in enumerate(b)], b)
        self.assertTrue(math.isfinite(sc))


class LowvolTest(unittest.TestCase):
    def test_picks_lowest_vol(self):
        rng = random.Random(7)
        closes = {"QQQ": _path(_qqq())}
        vols = {f"V{i:02d}": (0.004 if i < 10 else 0.03) for i in range(20)}
        for s, v in vols.items():
            closes[s] = _path([0.0] + [rng.gauss(0, v) for _ in range(N - 1)])
        w = LV.LowvolNdx(list(closes)).decide(_hist(DATES, closes), {})
        self.assertEqual(set(w), {f"V{i:02d}" for i in range(10)})


class DualmomTest(unittest.TestCase):
    def _closes(self, qqq_up: bool):
        rng = random.Random(8)
        q = _path([0.0] + [(0.002 if qqq_up else -0.002) for _ in range(N - 1)])
        closes = {"QQQ": q}
        for i in range(8):
            closes[f"S{i}"] = _path([0.0] + [0.0005 * i + rng.gauss(0, 0.001) for _ in range(N - 1)])
        return closes

    def test_trend_on_top5(self):
        closes = self._closes(True)
        w = DM.DualmomTrendNdx(list(closes)).decide(_hist(DATES, closes), {})
        self.assertEqual(set(w), {"S7", "S6", "S5", "S4", "S3"})
        self.assertAlmostEqual(sum(w.values()), 1.0)

    def test_trend_off_cash(self):
        closes = self._closes(False)
        st: dict = {}
        self.assertEqual(DM.DualmomTrendNdx(list(closes)).decide(_hist(DATES, closes), st), {})
        self.assertEqual(st["month"], [DATES[-1].year, DATES[-1].month])   # 현금은 '결정됨'(재시도 아님)

    def test_short_qqq_history_defers(self):
        closes = self._closes(True)
        self.assertIsNone(DM.DualmomTrendNdx(["S1"]).select(_hist(DATES, closes, upto=150),
                                                           ["S1"], DATES[149]))


class RebalanceTimingTest(unittest.TestCase):
    def test_monthly_only(self):
        rng = random.Random(9)
        closes = {"QQQ": _path(_qqq())}
        for i in range(25):
            closes[f"V{i:02d}"] = _path([0.0] + [rng.gauss(0, 0.003 + 0.001 * i) for _ in range(N - 1)])
        s = LV.LowvolNdx(list(closes))
        st: dict = {}
        calls = []
        orig = s.select

        def spy(h, c, today):
            calls.append(today)
            return orig(h, c, today)
        s.select = spy
        for t in range(260, N):
            s.decide(_hist(DATES, closes, upto=t + 1), st)
        months = {(d.year, d.month) for d in DATES[260:N]}
        self.assertEqual(len(calls), len(months))
        for d in calls[1:]:                      # 첫 호출 제외 모두 그 달 첫 거래일
            prev = DATES[DATES.index(d) - 1]
            self.assertNotEqual((prev.year, prev.month), (d.year, d.month))


class RosterTest(unittest.TestCase):
    def test_roster_includes_and_injects_universe(self):
        roster = {s.name: s for s in build_roster(mom_universe=["AAPL", "MSFT"])}
        for n in NAMES:
            self.assertIn(n, roster)
            self.assertEqual(roster[n].universe(), ["QQQ", "AAPL", "MSFT"])
            self.assertEqual(roster[n].paper_start, date(2026, 12, 8))   # 소급 페이퍼 없음 → WARMUP

    def test_frozen_params(self):
        self.assertEqual((HI.LOOKBACK, HI.TOP_N), (252, 10))
        self.assertEqual((RM.LOOKBACK, RM.SKIP, RM.TOP_N), (252, 21, 10))
        self.assertEqual((LV.VOL_WIN, LV.TOP_N), (126, 10))
        self.assertEqual((DM.LOOKBACK, DM.SMA_WIN, DM.TOP_N), (126, 200, 5))

    def test_expectations_registered(self):
        import json
        exp = json.loads((ROOT / "docs/loop/backtest_expectations.json").read_text())["strategies"]
        for n in NAMES:
            self.assertIn("exp_annual_log_excess_vs_qqq", exp[n])


if __name__ == "__main__":
    unittest.main()
