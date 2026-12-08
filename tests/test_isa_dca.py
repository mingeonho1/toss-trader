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
    assert [r.name for r in m.GRID] == [
        "DCA", "DIP_ONLY_5_10", "DIP_ONLY_10_20", "DIP_ONLY_MAXWAIT12", "HYBRID_70", "HYBRID_85",
        "VOLSCALED_85",
        "DIP_ONLY_5_10_MW1", "DIP_ONLY_5_10_MW2", "DIP_ONLY_5_10_MW3",
        "HYBRID_70_MW1", "HYBRID_70_MW2", "HYBRID_70_MW3",
        "HYBRID_85_MW1", "HYBRID_85_MW2", "HYBRID_85_MW3"]
    r = {x.name: x for x in m.GRID}
    assert r["HYBRID_70_MW2"].invest_frac == 0.70 and r["HYBRID_70_MW2"].max_wait == 2
    assert r["DIP_ONLY_5_10_MW3"].invest_frac == 0.0 and r["DIP_ONLY_5_10_MW3"].tiers == (0.05, 0.10)
    assert m.ROUND2_NAMES == tuple(x.name for x in m.GRID[7:])


def test_mw1_invests_all_cash_monthly_like_dca():
    px = [100.0 + (i % 17) - 0.3 * (i % 5) for i in range(400)]   # 하락 구간 포함
    mk = _mk(px)
    base = m.simulate(mk, m.GRID[0], 1000, 0, len(mk.dates))
    for r in m.GRID:
        if r.name.endswith("_MW1"):
            out = m.simulate(mk, r, 1000, 0, len(mk.dates))
            assert out["final_pre_tax"] == pytest.approx(base["final_pre_tax"], rel=1e-12)
            assert out["final_cash"] == pytest.approx(0.0, abs=1e-9)
            assert out["max_cash_ratio"] == pytest.approx(0.0, abs=1e-9)
            assert out["dip_deployments"] == 0
            assert out["maxwait_deployments"] == out["months"]


def test_mw2_holds_one_month_then_deploys():
    mk = _mk([100.0] * 300)
    rule = m.Rule("w", 0.0, (0.05, 0.10), (0.30, 0.40), max_wait=2)
    r = m.simulate(mk, rule, 1000, 0, len(mk.dates), commission=0.0)
    assert r["maxwait_deployments"] == r["months"] // 2
    assert r["final_cash"] == pytest.approx(1000 * (r["months"] % 2))
    assert r["max_cash_ratio"] > 0


def _met(**kw):
    base = {"med5y": 0.0, "win3y": 0.0, "p5_5y": 0.0, "xirr": 0.1, "mdd": 0.3}
    base.update(kw)
    return base


def test_rank_rules_lexicographic_with_tolerance():
    met = {"A": _met(med5y=-0.05),                        # (a) 큰 차이 → 최하
           "B": _met(med5y=-0.0005, win3y=0.10),          # (a) 허용오차 이내 → (b)로 결정
           "C": _met(med5y=0.0, win3y=0.30),
           "D": _met(med5y=0.0, win3y=0.30, p5_5y=-0.01),  # (b) 동률 → (c)
           "E": _met(med5y=0.0, win3y=0.31, p5_5y=-0.05)}  # (b) 허용오차(2%p) 이내 → (c) 에서 밀림
    order = [n for n, _ in m.rank_rules(met)]
    # E 는 win3y 가 최고(0.31) 이므로 최상위 묶음 {E,C,D}(0.31-0.02 이내) 안에서 (c) 로 정렬 → C, D, E
    assert order == ["C", "D", "E", "B", "A"]
    assert [r for _, r in m.rank_rules(met)] == [1, 2, 3, 4, 5]


def test_rank_rules_ties_fall_to_xirr_mdd_then_name():
    met = {"z": _met(), "a": _met(), "m": _met(mdd=0.2), "x": _met(xirr=0.2)}
    assert [n for n, _ in m.rank_rules(met)] == ["x", "m", "a", "z"]
    # mdd 는 낮을수록 좋음: 허용오차(1%p) 밖이면 낮은 쪽이 앞
    met2 = {"hi": _met(mdd=0.35), "lo": _met(mdd=0.25)}
    assert [n for n, _ in m.rank_rules(met2)] == ["lo", "hi"]


def test_rank_metrics_base_defaults_and_win_epsilon():
    mk = _mk([100.0 + (i % 13) for i in range(900)])
    rules = (m.GRID[0], m.GRID[7])                                   # DCA, DIP_ONLY_5_10_MW1(동일 동작)
    roll = m.rolling(mk, rules, 1000, 3)
    summ = m.rolling_summary(roll)
    assert summ["DIP_ONLY_5_10_MW1"]["win_rate"] == 0.0              # 부동소수 잡음은 승리가 아님
    assert summ["DIP_ONLY_5_10_MW1"]["min_excess_pct"] == pytest.approx(0.0, abs=1e-9)
    full = {r.name: m.simulate(mk, r, 1000, 0, len(mk.dates), keep_path=False) for r in rules}
    mt = m.rank_metrics(full, summ, summ)
    assert mt["DCA"]["med5y"] == 0.0 and mt["DCA"]["win3y"] == 0.0


def test_splice_series_appends_after_primary_end():
    prim = [(date(2026, 9, 16), 1300.0), (date(2026, 9, 17), 1310.0), (date(2026, 9, 18), 1320.0)]
    sec = [(date(2026, 9, 17), 1311.0), (date(2026, 9, 18), 1321.0),
           (date(2026, 9, 21), 1330.0), (date(2026, 9, 22), 1335.0)]
    out, info = m.splice_series(prim, sec)
    assert [d for d, _ in out][-3:] == [date(2026, 9, 18), date(2026, 9, 21), date(2026, 9, 22)]
    assert out[2] == (date(2026, 9, 18), 1320.0)               # primary 값 유지
    assert out[3] == (date(2026, 9, 21), 1330.0)               # 수준 보정 없음
    assert info["n_appended"] == 2 and info["overlap_n"] == 2
    assert info["overlap_mean_ratio"] == pytest.approx((1311 / 1310 + 1321 / 1320) / 2)
    out2, info2 = m.splice_series(prim, prim)
    assert out2 == prim and info2["n_appended"] == 0 and info2["appended_first"] is None


def test_asof_and_tracking_stats_identical_series():
    ds = _dates(300)
    px = [100.0 * math.exp(0.001 * i + 0.01 * math.sin(i)) for i in range(300)]
    # 같은 시계열을 하루 늦게 따라가는 실제 ETF: 전일 정렬(strict)이면 추적오차 0
    act_d = [d + timedelta(days=1) for d in ds]
    assert m.asof_values(ds, px, [ds[0]], strict=True) == [None]
    st = m.tracking_stats(act_d, px, ds, px, strict=True)
    assert st["te_annual"] == pytest.approx(0.0, abs=1e-9)
    assert st["corr"] == pytest.approx(1.0)
    assert st["cum_gap"] == pytest.approx(0.0, abs=1e-12)
    # 실제가 연 1%p 느리게 따라가면 갭이 그만큼 누적
    slow = [p * (1 - 0.01 / 252) ** i for i, p in enumerate(px)]
    st2 = m.tracking_stats(act_d, slow, ds, px, strict=True)
    assert st2["cum_gap"] < 0 and st2["te_annual"] < 1e-3


def test_spearman():
    assert m.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert m.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert m.spearman([1, 1, 2], [1, 1, 2]) == pytest.approx(1.0)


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
