"""ISA 월 적립 규칙 백테스트 — DCA vs 하락 시 추가매수(연구 전용, 주문 없음).

순수 함수만 둔다. 가격/환율 시계열은 호출자가 주입한다(scripts/isa_dca_backtest.py).
모든 금액은 KRW. 국내 상장 미국지수 ETF(환노출) ≈ 미국 ETF 총수익 × USDKRW 로 근사한다.

사전등록(결과 보기 전 고정): 아래 GRID 와 상수는 결과를 보고 바꾸지 않는다.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

# ── 고정 상수(가정) ──────────────────────────────────────────────────────────
W_SPX, W_NDX = 0.70, 0.30          # 목표 비중
REBAL_BAND = 0.05                   # 연 1회(1월 첫 거래일) 비중 이탈 > 5%p 면 리밸런싱
TER = 0.0007                        # 국내 ETF 총보수 가정(연, 두 ETF 동일)
US_ER = {"SPY": 0.000945, "QQQ": 0.0020}   # 미국 ETF 보수(수정종가에 이미 반영 → 되돌려 더함)
COMMISSION = 0.00015                # 매매 수수료(편도, 금액 대비)
ISA_EXEMPT = 2_000_000              # ISA 비과세 한도(일반형)
ISA_TAX = 0.099                     # 초과분 분리과세율
LOOKBACK = 252                      # 고점 기준 기간(거래일)
VOL_WIN = 63                        # 실현변동성 기간(거래일)
MONTH_DAYS = 21                     # 일 변동성 → 월 환산


@dataclass(frozen=True)
class Rule:
    name: str
    invest_frac: float = 1.0        # 입금 즉시 투자 비율(나머지는 현금 대기)
    tiers: tuple = ()               # 낙폭 단계(비율) 또는 vol_scaled 면 월환산 σ 배수
    deploy: tuple = ()              # 단계별 투입 비율(그 시점 현금 대비)
    max_wait: int | None = None     # 투입 없이 N번째 입금이면 현금 전액 투입
    vol_scaled: bool = False


# ── 사전등록 그리드(동결) ────────────────────────────────────────────────────
GRID: tuple[Rule, ...] = (
    Rule("DCA"),
    Rule("DIP_ONLY_5_10", 0.0, (0.05, 0.10), (0.30, 0.40)),
    Rule("DIP_ONLY_10_20", 0.0, (0.10, 0.20), (0.30, 0.40)),
    Rule("DIP_ONLY_MAXWAIT12", 0.0, (0.05, 0.10), (0.30, 0.40), 12),
    Rule("HYBRID_70", 0.70, (0.05, 0.10), (0.30, 0.40), 6),
    Rule("HYBRID_85", 0.85, (0.05, 0.10), (0.30, 0.40), 6),
    Rule("VOLSCALED_85", 0.85, (1.5, 3.0), (0.30, 0.40), 6, True),
)


@dataclass(frozen=True)
class Market:
    dates: list
    spx: list          # KRW 가격(비용 반영) — S&P500 ETF 대용, 낙폭 신호 기준
    ndx: list          # KRW 가격(비용 반영) — 나스닥100 ETF 대용
    hi: list           # spx 의 직전 LOOKBACK 거래일(당일 포함) 최고가
    sig_m: list        # spx 일간 로그수익률 VOL_WIN 표준편차 × sqrt(21)
    mstarts: list      # 각 월 첫 거래일 인덱스


# ── 데이터 가공 ──────────────────────────────────────────────────────────────
def ffill_on(dates: list[date], src_dates: list[date], src_vals: list[float]) -> list[float]:
    """src 를 dates 위로 전진채움(dates 이전 최근값). 앞쪽 값이 없으면 첫 값."""
    out, j, last = [], 0, src_vals[0]
    for d in dates:
        while j < len(src_dates) and src_dates[j] <= d:
            last = src_vals[j]
            j += 1
        out.append(last)
    return out


def fee_adjust(px: list[float], add_back: float, ter: float, days_per_year: int = 252) -> list[float]:
    """일별 (add_back - ter)/252 만큼 누적 보정(미국 보수 환원 후 국내 보수 차감)."""
    f = 1.0 + (add_back - ter) / days_per_year
    return [p * f ** i for i, p in enumerate(px)]


def build_market(dates: list[date], spx: list[float], ndx: list[float],
                 lookback: int = LOOKBACK, vol_win: int = VOL_WIN) -> Market:
    hi, sig = [], []
    rets = [0.0] + [math.log(spx[i] / spx[i - 1]) for i in range(1, len(spx))]
    for i in range(len(spx)):
        hi.append(max(spx[max(0, i - lookback + 1): i + 1]))
        w = rets[max(1, i - vol_win + 1): i + 1]
        if len(w) >= 2:
            m = sum(w) / len(w)
            sd = math.sqrt(sum((x - m) ** 2 for x in w) / (len(w) - 1))
        else:
            sd = 0.0
        sig.append(sd * math.sqrt(MONTH_DAYS))
    ms = [i for i in range(len(dates)) if i == 0 or dates[i].month != dates[i - 1].month]
    return Market(list(dates), list(spx), list(ndx), hi, sig, ms)


# ── 지표 ─────────────────────────────────────────────────────────────────────
def isa_tax(final: float, contributed: float, exempt: float = ISA_EXEMPT,
            rate: float = ISA_TAX) -> float:
    return max(0.0, final - contributed - exempt) * rate


def xirr(flows: list[tuple[date, float]]) -> float:
    """금액가중수익률(연). 이분법. flows: (날짜, 금액) — 납입 음수, 평가액 양수."""
    t0 = flows[0][0]

    def npv(r: float) -> float:
        return sum(cf / (1 + r) ** ((d - t0).days / 365.0) for d, cf in flows)

    lo, hi = -0.99, 10.0
    if npv(lo) * npv(hi) > 0:
        return float("nan")
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(lo) * npv(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def max_drawdown(xs: list[float]) -> float:
    peak, mdd = -math.inf, 0.0
    for x in xs:
        peak = max(peak, x)
        if peak > 0:
            mdd = max(mdd, 1 - x / peak)
    return mdd


def percentile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    if not s:
        return float("nan")
    k = (len(s) - 1) * q
    f = math.floor(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


# ── 시뮬레이션 ───────────────────────────────────────────────────────────────
def simulate(mk: Market, rule: Rule, monthly: float, start: int, end: int, *,
             cash_rate: float = 0.0, commission: float = COMMISSION,
             band: float = REBAL_BAND, keep_path: bool = True) -> dict:
    """[start, end) 거래일 구간. start 는 월 첫 거래일이어야 한다. 매 월 첫 거래일 입금."""
    mset = set(mk.mstarts)
    us = uq = cash = contributed = 0.0
    flows: list[tuple[date, float]] = []
    wealth: list[float] = []
    cash_ratios: list[float] = []
    fired: set[int] = set()
    waiting = deployments = maxwait_deploys = rebals = 0

    def buy(amount: float) -> None:
        nonlocal us, uq, cash
        net = amount * (1 - commission)
        us += net * W_SPX / mk.spx[i]
        uq += net * W_NDX / mk.ndx[i]
        cash -= amount

    for i in range(start, end):
        d = mk.dates[i]
        if i > start and cash_rate and cash > 0:
            cash *= (1 + cash_rate) ** ((d - mk.dates[i - 1]).days / 365.0)
        if i in mset:
            cash += monthly
            contributed += monthly
            flows.append((d, -monthly))
            if rule.invest_frac > 0:
                buy(monthly * rule.invest_frac)
            if rule.max_wait:
                waiting += 1
                if waiting >= rule.max_wait:
                    if cash > 0:
                        buy(cash)
                        maxwait_deploys += 1
                    waiting = 0
            hv = us * mk.spx[i] + uq * mk.ndx[i]
            if d.month == 1 and i != start and hv > 0 and abs(us * mk.spx[i] / hv - W_SPX) > band:
                trade = abs(us * mk.spx[i] - W_SPX * hv)
                hv -= 2 * trade * commission
                us, uq = W_SPX * hv / mk.spx[i], W_NDX * hv / mk.ndx[i]
                rebals += 1
        if rule.tiers:
            p, h = mk.spx[i], mk.hi[i]
            if p >= h:
                fired = set()
            dd = 1 - p / h
            for k, (t, frac) in enumerate(zip(rule.tiers, rule.deploy)):
                thr = t * mk.sig_m[i] if rule.vol_scaled else t
                if k not in fired and dd >= thr and thr > 0:
                    fired.add(k)
                    if cash > 0:
                        buy(cash * frac)
                        deployments += 1
                        waiting = 0
        w = us * mk.spx[i] + uq * mk.ndx[i] + cash
        wealth.append(w)
        cash_ratios.append(cash / w if w > 0 else 0.0)

    final = wealth[-1]
    last = mk.dates[end - 1]
    tax = isa_tax(final, contributed)
    out = {
        "rule": rule.name, "start": mk.dates[start].isoformat(), "end": last.isoformat(),
        "months": len(flows), "contributed": contributed, "final_pre_tax": final,
        "tax": tax, "final_post_tax": final - tax,
        "xirr": xirr(flows + [(last, final)]),
        "xirr_post_tax": xirr(flows + [(last, final - tax)]),
        "mdd_wealth": max_drawdown(wealth),
        "avg_cash_ratio": sum(cash_ratios) / len(cash_ratios),
        "max_cash_ratio": max(cash_ratios),
        "final_cash": cash,
        "dip_deployments": deployments, "maxwait_deployments": maxwait_deploys,
        "rebalances": rebals,
    }
    if keep_path:
        out["wealth_path"] = wealth
    return out


def rolling(mk: Market, rules, monthly: float, years: int, first_ms: int = 0, **kw) -> dict:
    """월 첫 거래일마다 시작하는 years 년 창(12*years 회 입금). 반환: {rule: [최종자산...]}, 창 시작일."""
    ms = [i for i in mk.mstarts if i >= first_ms]
    n = 12 * years
    starts = list(range(len(ms) - n)) if len(ms) > n else []
    res: dict[str, list[float]] = {r.name: [] for r in rules}
    for j in starts:
        s, e = ms[j], ms[j + n]
        for r in rules:
            res[r.name].append(simulate(mk, r, monthly, s, e, keep_path=False, **kw)["final_pre_tax"])
    return {"start_dates": [mk.dates[ms[j]].isoformat() for j in starts], "final": res}


def rolling_summary(roll: dict, base: str = "DCA") -> dict:
    b = roll["final"][base]
    out = {}
    for name, xs in roll["final"].items():
        if name == base or not xs:
            continue
        ex = [(x - y) / y for x, y in zip(xs, b)]
        exk = [x - y for x, y in zip(xs, b)]
        out[name] = {
            "n_windows": len(xs),
            "win_rate": sum(1 for e in ex if e > 0) / len(ex),
            "median_excess_pct": percentile(ex, 0.5),
            "p5_excess_pct": percentile(ex, 0.05),
            "p95_excess_pct": percentile(ex, 0.95),
            "median_excess_krw": percentile(exk, 0.5),
            "p5_excess_krw": percentile(exk, 0.05),
        }
    return out
