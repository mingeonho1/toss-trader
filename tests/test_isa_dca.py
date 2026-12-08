"""isa_dca: 합성 시계열로 DCA 산술·단계 발동/재무장·최대대기·XIRR·세금·롤링 창 수 검증."""
from datetime import date, timedelta
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from toss_trader import isa_dca as m  # noqa: E402


def _dates(n, start=date(2020, 1, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _mk(prices, ndx=None):
    ds = _dates(len(prices))
    return m.build_market(ds, prices, ndx or list(prices))


def test_dca_flat_series_keeps_contributions_minus_commission():
    mk = _mk([100.0] * 130)
    r = m.simulate(mk, m.GRID[0], 1000, 0, len(mk.dates))
    n = r["months"]
    assert n == len(mk.mstarts)
    assert r["contributed"] == 1000 * n
    assert r["final_pre_tax"] == pytest.approx(1000 * n * (1 - m.COMMISSION))
    assert r["avg_cash_ratio"] == pytest.approx(0.0)


def test_dca_linear_series_units():
    px = [100.0 + i for i in range(130)]
    mk = _mk(px)
    r = m.simulate(mk, m.GRID[0], 1000, 0, len(mk.dates), commission=0.0)
    units = sum(1000 / px[i] for i in mk.mstarts)
    assert r["final_pre_tax"] == pytest.approx(units * px[-1])


def _crash_path():
    # 30일 상승 → -6% → -12% → 신고가 회복 → 다시 -6%
    return [100.0 + i for i in range(30)] + [129 * 0.94] * 5 + [129 * 0.88] * 5 \
        + [130.0] * 5 + [130 * 0.94] * 5


def test_tiers_fire_once_and_rearm_on_new_high():
    mk = _mk(_crash_path())
    rule = m.Rule("t", 0.0, (0.05, 0.10), (0.30, 0.40))
    r = m.simulate(mk, rule, 1000, 0, len(mk.dates), commission=0.0)
    # tier1 at -6%, tier2 at -12%, re-arm at 130 high, tier1 again
    assert r["dip_deployments"] == 3


def test_deeper_gap_fires_both_tiers_in_order():
    px = [100.0] * 10 + [85.0] * 3
    mk = _mk(px)
    rule = m.Rule("t", 0.0, (0.05, 0.10), (0.30, 0.40))
    r = m.simulate(mk, rule, 1000, 0, len(mk.dates), commission=0.0)
    assert r["dip_deployments"] == 2
    assert r["final_cash"] == pytest.approx(1000 * 0.7 * 0.6)


def test_max_wait_deploys_all_cash():
    mk = _mk([100.0] * 300)   # no drawdown ever
    rule = m.Rule("w", 0.0, (0.05, 0.10), (0.30, 0.40), max_wait=3)
    r = m.simulate(mk, rule, 1000, 0, len(mk.dates), commission=0.0)
    assert r["dip_deployments"] == 0
    assert r["maxwait_deployments"] == r["months"] // 3
    assert r["final_cash"] == pytest.approx(1000 * (r["months"] % 3))


def test_xirr_sanity():
    flows = [(date(2020, 1, 1), -100.0), (date(2021, 1, 1), 110.0)]
    assert m.xirr(flows) == pytest.approx(0.10, abs=1e-3)
    assert m.xirr([(date(2020, 1, 1), -100.0), (date(2022, 1, 1), 100.0)]) == pytest.approx(0.0, abs=1e-6)


def test_isa_tax():
    assert m.isa_tax(10_000_000, 9_000_000) == 0.0
    assert m.isa_tax(15_000_000, 10_000_000) == pytest.approx(3_000_000 * 0.099)
    assert m.isa_tax(5_000_000, 10_000_000) == 0.0


def test_rolling_window_count():
    mk = _mk([100.0 + i * 0.1 for i in range(1100)])  # ~50 months
    n_ms = len(mk.mstarts)
    roll = m.rolling(mk, m.GRID[:2], 1000, 3)
    assert len(roll["start_dates"]) == n_ms - 36
    assert all(len(v) == n_ms - 36 for v in roll["final"].values())
    s = m.rolling_summary(roll)
    assert s["DIP_ONLY_5_10"]["n_windows"] == n_ms - 36


def test_grid_frozen():
    assert [r.name for r in m.GRID] == ["DCA", "DIP_ONLY_5_10", "DIP_ONLY_10_20",
                                        "DIP_ONLY_MAXWAIT12", "HYBRID_70", "HYBRID_85",
                                        "VOLSCALED_85"]


@pytest.mark.network
def test_real_market_loads():
    import importlib.util, pathlib
    p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "isa_dca_backtest.py"
    spec = importlib.util.spec_from_file_location("isa_bt", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mk, meta = mod.load_market()
    assert meta["first"] <= "1999-04-01" and meta["n_days"] > 6000
    assert all(math.isfinite(x) and x > 0 for x in mk.spx)
