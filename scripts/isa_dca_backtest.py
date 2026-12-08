#!/usr/bin/env python3
"""ISA 월 적립: DCA vs 하락 추가매수 규칙 백테스트 → reports/isa_dca_backtest.{md,json}.

연구 전용(브로커 API·주문 없음). 데이터: SPY/QQQ 수정종가(총수익) + FRED DEXKOUS.
    python scripts/isa_dca_backtest.py [--monthly 250000] [--cash-rate 0.0] [--out reports]
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from toss_trader import histdata  # noqa: E402
from toss_trader import isa_dca as m  # noqa: E402

PERIODS = [("닷컴 2000-03~2002-12", date(2000, 3, 1), date(2002, 12, 31)),
           ("금융위기 2007-10~2009-12", date(2007, 10, 1), date(2009, 12, 31)),
           ("코로나 2020-01~2020-12", date(2020, 1, 1), date(2020, 12, 31)),
           ("2022 긴축 2022-01~2022-12", date(2022, 1, 1), date(2022, 12, 31))]
HORIZONS = (3, 5, 10)
SENS_CASH = 0.025


def load_market(ter: float = m.TER) -> tuple[m.Market, dict]:
    spy = histdata.load_symbol("SPY")
    qqq = histdata.load_symbol("QQQ")
    fx = histdata.load_fred("DEXKOUS")
    qd = {c.dt: c.close for c in qqq}
    sd = {c.dt: c.close for c in spy}
    fx_end = fx[-1].dt
    dates = sorted(d for d in sd if d in qd and fx[0].dt <= d <= fx_end)
    fxv = m.ffill_on(dates, [c.dt for c in fx], [c.close for c in fx])
    fx_set = {c.dt for c in fx}
    spx = m.fee_adjust([sd[d] * f for d, f in zip(dates, fxv)], m.US_ER["SPY"], ter)
    ndx = m.fee_adjust([qd[d] * f for d, f in zip(dates, fxv)], m.US_ER["QQQ"], ter)
    mk = m.build_market(dates, spx, ndx)
    meta = {"first": dates[0].isoformat(), "last": dates[-1].isoformat(), "n_days": len(dates),
            "fx_ffilled_days": sum(1 for d in dates if d not in fx_set),
            "spy_last": spy[-1].dt.isoformat(), "fx_last": fx_end.isoformat()}
    return mk, meta


def first_start(mk: m.Market) -> int:
    return next(i for i in mk.mstarts if i >= m.VOL_WIN)


def idx_range(mk: m.Market, a: date, b: date) -> tuple[int, int]:
    s = next(i for i in mk.mstarts if mk.dates[i] >= a)
    e = max(i for i, d in enumerate(mk.dates) if d <= b) + 1
    return s, e


def full_runs(mk, monthly, **kw) -> dict:
    s, e = first_start(mk), len(mk.dates)
    return {r.name: m.simulate(mk, r, monthly, s, e, keep_path=False, **kw) for r in m.GRID}


def run(monthly: float, cash_rate: float) -> dict:
    mk, meta = load_market()
    fs = first_start(mk)
    full = full_runs(mk, monthly, cash_rate=cash_rate)
    # 연말 자산 경로(HTML 용, 연말 마지막 거래일)
    ye = [i for i in range(fs, len(mk.dates) - 1) if mk.dates[i + 1].year != mk.dates[i].year]
    paths = {}
    for r in m.GRID:
        wp = m.simulate(mk, r, monthly, fs, len(mk.dates), cash_rate=cash_rate)["wealth_path"]
        paths[r.name] = [[mk.dates[i].isoformat(), round(wp[i - fs])] for i in ye]
    roll = {}
    for y in HORIZONS:
        rr = m.rolling(mk, m.GRID, monthly, y, first_ms=fs, cash_rate=cash_rate)
        roll[f"{y}y"] = {"n_windows": len(rr["start_dates"]),
                         "first_start": rr["start_dates"][0], "last_start": rr["start_dates"][-1],
                         "summary": m.rolling_summary(rr)}
    periods = []
    for label, a, b in PERIODS:
        s, e = idx_range(mk, a, b)
        res = {r.name: m.simulate(mk, r, monthly, s, e, keep_path=False, cash_rate=cash_rate)
               for r in m.GRID}
        periods.append({"label": label, "start": mk.dates[s].isoformat(),
                        "end": mk.dates[e - 1].isoformat(), "results": res})
    sens = {}
    alt_cash = SENS_CASH if cash_rate != SENS_CASH else 0.0
    sens[f"cash_rate={alt_cash}"] = full_runs(mk, monthly, cash_rate=alt_cash)
    rr_cash = {}
    for y in HORIZONS:
        rr = m.rolling(mk, m.GRID, monthly, y, first_ms=fs, cash_rate=alt_cash)
        rr_cash[f"{y}y"] = m.rolling_summary(rr)
    sens[f"cash_rate={alt_cash}_rolling"] = rr_cash
    sens["commission=0.001"] = full_runs(mk, monthly, cash_rate=cash_rate, commission=0.001)
    mk_ter, _ = load_market(ter=0.005)
    sens["ter=0.005"] = full_runs(mk_ter, monthly, cash_rate=cash_rate)
    return {
        "params": {"monthly": monthly, "cash_rate": cash_rate, "ter": m.TER, "us_er_added_back": m.US_ER,
                   "commission": m.COMMISSION, "isa_exempt": m.ISA_EXEMPT, "isa_tax": m.ISA_TAX,
                   "weights": [m.W_SPX, m.W_NDX], "rebal_band": m.REBAL_BAND,
                   "lookback": m.LOOKBACK, "vol_win": m.VOL_WIN,
                   "grid": [r.__dict__ for r in m.GRID]},
        "data": meta, "sim_start": mk.dates[fs].isoformat(),
        "full": full, "year_end_wealth": paths, "rolling": roll,
        "periods": periods, "sensitivity": sens,
    }


# ── 리포트 ───────────────────────────────────────────────────────────────────
def won(x: float) -> str:
    return f"{x / 10000:,.0f}만"


def pct(x: float, d: int = 1) -> str:
    return f"{x * 100:+.{d}f}%" if x == x else "n/a"


def pp(x: float, d: int = 1) -> str:
    return f"{x * 100:.{d}f}%"


def rule_text(r: m.Rule) -> str:
    if not r.tiers:
        return "매월 입금액 100%를 70/30으로 즉시 매수."
    unit = "×σ월" if r.vol_scaled else ""
    tiers = ", ".join(f"낙폭 {t if r.vol_scaled else pp(t, 0)}{unit} → 현금의 {pp(p, 0)}"
                      for t, p in zip(r.tiers, r.deploy))
    head = (f"매월 입금액의 {pp(r.invest_frac, 0)}는 즉시 매수, 나머지는 현금 대기."
            if r.invest_frac > 0 else "입금액 전액을 현금으로 대기.")
    mw = (f" 투입 없이 {r.max_wait}번째 입금일이 되면 현금 전액 매수(카운터 리셋)."
          if r.max_wait else " 최대 대기 규칙 없음.")
    return f"{head} 단계: {tiers}.{mw}"


def render(res: dict) -> str:
    P, D, F = res["params"], res["data"], res["full"]
    dca = F["DCA"]
    L = []
    a = L.append
    a("# ISA 월 적립: DCA vs 하락 시 추가매수 규칙 백테스트\n")
    a(f"- 생성: `scripts/isa_dca_backtest.py --monthly {P['monthly']:.0f} --cash-rate {P['cash_rate']}`")
    a(f"- 시뮬레이션 기간: {res['sim_start']} ~ {D['last']} (월 납입 {P['monthly']:,.0f}원, 70% S&P500 / 30% 나스닥100, KRW 기준)")
    a("- 연구용 계산 결과입니다. 주문·브로커 연동은 없습니다.\n")

    a("## 1. 요약 표 (전체 기간, 현금이자 "
      f"{pp(P['cash_rate'])})\n")
    a("| 전략 | 납입 | 최종(세전) | 최종(세후) | DCA 대비(세전) | XIRR | 자산 MDD | 평균 현금비중 | 최대 현금비중 | 하락투입 | 롤링3y 승률 | 롤링5y 승률 | 롤링10y 승률 |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, r in F.items():
        wr = [res["rolling"][f"{y}y"]["summary"].get(name, {}).get("win_rate") for y in HORIZONS]
        wrs = ["—" if w is None else pp(w, 0) for w in wr]
        a(f"| {name} | {won(r['contributed'])} | {won(r['final_pre_tax'])} | {won(r['final_post_tax'])} | "
          f"{pct(r['final_pre_tax'] / dca['final_pre_tax'] - 1)} | {pp(r['xirr'], 2)} | {pp(r['mdd_wealth'])} | "
          f"{pp(r['avg_cash_ratio'])} | {pp(r['max_cash_ratio'])} | {r['dip_deployments']} | " + " | ".join(wrs) + " |")
    a("\n금액 단위 '만'=만원. 승률 = 같은 시작월 DCA 대비 세전 최종자산이 더 큰 창의 비율.\n")

    a("## 2. 규칙 정의\n")
    a("사전등록: 아래 7개 규칙과 상수는 결과를 보기 전에 `src/toss_trader/isa_dca.py` 의 `GRID` 로 고정했습니다.\n")
    a("공통")
    a("- 매월 첫 거래일(미국 거래일 기준)에 입금. 매수는 항상 70/30 비율, 수수료 편도 "
      f"{pp(P['commission'], 3)}.")
    a(f"- 매년 1월 첫 거래일, 보유분 S&P 비중이 70%에서 {pp(P['rebal_band'], 0)}p 넘게 벗어나면 70/30으로 리밸런싱(모든 전략 공통, 매도+매수 수수료 부과).")
    a(f"- 하락 신호: S&P500 ETF 대용(KRW 가격)의 직전 {P['lookback']}거래일(당일 포함) 최고가 대비 낙폭. "
      "에피소드 안에서 각 단계는 처음 넘을 때 1회만 발동, 더 깊은 단계는 별도로 발동 가능. "
      "가격이 252일 최고가를 다시 찍으면(당일 종가 = 롤링 최고가) 모든 단계 재무장.")
    a("- 같은 날 여러 단계를 동시에 넘으면 얕은 단계부터 차례로 발동(각각 그 시점 남은 현금 기준). 같은 날 입금이 있으면 입금 처리 후 신호 판정.")
    a(f"- VOLSCALED: 단계 임계 = k × σ월, σ월 = 직전 {P['vol_win']}거래일 일간 로그수익률 표준편차 × √21. "
      "지시의 'k ∈ {1.5σ, 3σ}'는 1단계 1.5σ·2단계 3σ 로 해석했습니다(투입 30%/40%).")
    a("- 최대 대기: 입금일마다 카운터 +1, 하락 투입이 일어나면 0. 카운터가 N이 되는 입금일에 현금 전액 매수.\n")
    a("| 전략 | 규칙 |")
    a("|---|---|")
    for r in m.GRID:
        a(f"| {r.name} | {rule_text(r)} |")
    a("")

    a("## 3. 데이터·가정\n")
    a(f"- 가격: Yahoo SPY·QQQ 수정종가(배당 재투자 총수익), {D['first']} ~ {D['spy_last']}. QQQ 상장(1999-03-10)이 시작점을 정합니다.")
    a(f"- 환율: FRED DEXKOUS(원/달러 일별 정오 매입률). 미국 거래일에 맞추고 환율 휴일은 직전값으로 채움({D['fx_ffilled_days']}일). "
      f"FRED 최신치가 {D['fx_last']} 이어서 분석 종료일도 그날로 맞췄습니다.")
    a("- 국내 상장 ETF(예: TIGER 미국S&P500, TIGER 미국나스닥100, 환노출)는 2020년 전후 상장이라, 그 이전 구간은 "
      "'미국 ETF 총수익 × 원/달러'로 대체했습니다. 상장 이후 구간도 같은 대체 가격을 씁니다(실제 ETF 추적오차·괴리율 미반영).")
    a(f"- 보수: 미국 ETF 보수(SPY {pp(P['us_er_added_back']['SPY'], 4)}, QQQ {pp(P['us_er_added_back']['QQQ'], 2)})를 되돌려 더한 뒤 "
      f"국내 ETF 총보수 {pp(P['ter'], 2)}/년(가정)을 일할 차감. 배당은 수정종가 기준 재투자로 가정했으며 국내 ETF의 분배금·외국납부세액 처리 차이는 반영하지 않았습니다.")
    a(f"- 수수료: 매매 금액의 {pp(P['commission'], 3)}(가정). 환전 비용은 ETF NAV에 내재된 것으로 보고 추가하지 않음.")
    a(f"- 세금: 종료 시점 일괄 해지 가정, (최종 − 납입) 중 {P['isa_exempt']:,}원 초과분에 {pp(P['isa_tax'], 1)}. "
      "일반형 기준이며 서민형(400만원 비과세), 납입 한도(연 2,000만원), 의무가입 3년, 만기 연장·연금 이전은 반영하지 않았습니다. "
      "롤링 비교와 DCA 대비 차이는 세전 기준입니다.")
    a(f"- 현금 이자: 기본 {pp(P['cash_rate'])}/년(7장에 2.5%/년 결과 병기).")
    a("- 생존편향: 지수 ETF라 종목 생존편향은 없습니다. 다만 '미국 대형주·나스닥100이 이후 크게 오른 구간'이라는 표본 자체의 선택은 남습니다.")
    a("- 납입액 배율: 수수료·보수가 금액에 비례하므로 세전 결과는 월 납입액에 정비례합니다(20만원 = 0.8배, 30만원 = 1.2배). "
      "세후는 200만원 비과세 한도 때문에 정비례하지 않습니다.\n")

    a("## 4. 전체 기간 결과\n")
    a("| 전략 | 납입 | 최종(세전) | 세금 | 최종(세후) | XIRR 세전 | XIRR 세후 | 자산 MDD | 하락투입 | 최대대기 투입 | 리밸런싱 | 종료시 현금 |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, r in F.items():
        a(f"| {name} | {won(r['contributed'])} | {won(r['final_pre_tax'])} | {won(r['tax'])} | {won(r['final_post_tax'])} | "
          f"{pp(r['xirr'], 2)} | {pp(r['xirr_post_tax'], 2)} | {pp(r['mdd_wealth'])} | {r['dip_deployments']} | "
          f"{r['maxwait_deployments']} | {r['rebalances']} | {won(r['final_cash'])} |")
    a("\n자산 MDD는 납입이 계속 더해지는 총자산 기준이라 지수 자체의 낙폭보다 작게 나옵니다. 연말 자산 경로는 JSON `year_end_wealth` 에 있습니다.\n")

    a("## 5. 롤링 3/5/10년 비교 (DCA 대비, 세전)\n")
    for y in HORIZONS:
        R = res["rolling"][f"{y}y"]
        a(f"### {y}년 창 — {R['n_windows']}개 (시작월 {R['first_start'][:7]} ~ {R['last_start'][:7]})\n")
        a("| 전략 | DCA 초과 창 비율 | 초과수익 중앙값 | 하위 5% | 상위 5% | 중앙값(원) | 하위 5%(원) |")
        a("|---|---|---|---|---|---|---|")
        for name, s in R["summary"].items():
            a(f"| {name} | {pp(s['win_rate'], 0)} | {pct(s['median_excess_pct'], 2)} | {pct(s['p5_excess_pct'], 2)} | "
              f"{pct(s['p95_excess_pct'], 2)} | {s['median_excess_krw']:+,.0f} | {s['p5_excess_krw']:+,.0f} |")
        a("")
    a("창들은 서로 크게 겹치므로(월 단위로 1개월씩 이동) 독립 표본이 아닙니다. 10년 창은 사실상 몇 개의 큰 국면으로 결정됩니다.\n")

    a("## 6. 위기 구간별 동작\n")
    a("각 구간 시작월에 새로 시작(잔고 0)해 구간 끝에서 평가했습니다.\n")
    for p in res["periods"]:
        dp = p["results"]["DCA"]
        a(f"### {p['label']} ({p['start']} ~ {p['end']})\n")
        a("| 전략 | 납입 | 최종(세전) | DCA 대비 | 하락투입 | 최대대기 투입 | 최대 현금비중 | 종료시 현금 |")
        a("|---|---|---|---|---|---|---|---|")
        for name, r in p["results"].items():
            a(f"| {name} | {won(r['contributed'])} | {won(r['final_pre_tax'])} | "
              f"{pct(r['final_pre_tax'] / dp['final_pre_tax'] - 1, 2)} | {r['dip_deployments']} | "
              f"{r['maxwait_deployments']} | {pp(r['max_cash_ratio'])} | {won(r['final_cash'])} |")
        a("")

    a("## 7. 민감도\n")
    S = res["sensitivity"]
    keys = [k for k in S if not k.endswith("_rolling")]
    a("전체 기간 세전 최종자산(DCA 대비)\n")
    a("| 전략 | 기본 | " + " | ".join(keys) + " |")
    a("|---|---|" + "---|" * len(keys))
    for name in F:
        cells = [f"{won(F[name]['final_pre_tax'])} ({pct(F[name]['final_pre_tax'] / dca['final_pre_tax'] - 1)})"]
        for k in keys:
            r, b = S[k][name], S[k]["DCA"]
            cells.append(f"{won(r['final_pre_tax'])} ({pct(r['final_pre_tax'] / b['final_pre_tax'] - 1)})")
        a(f"| {name} | " + " | ".join(cells) + " |")
    rk = next(k for k in S if k.endswith("_rolling"))
    a(f"\n롤링 승률 — 현금이자 기본 vs `{rk.replace('_rolling', '')}`\n")
    a("| 전략 | " + " | ".join(f"{y}y 기본 | {y}y 변경" for y in HORIZONS) + " |")
    a("|---|" + "---|" * (2 * len(HORIZONS)))
    for name in F:
        if name == "DCA":
            continue
        cells = []
        for y in HORIZONS:
            cells += [pp(res["rolling"][f"{y}y"]["summary"][name]["win_rate"], 0),
                      pp(S[rk][f"{y}y"][name]["win_rate"], 0)]
        a(f"| {name} | " + " | ".join(cells) + " |")
    a("\n`commission=0.001` 은 편도 0.1%, `ter=0.005` 는 두 ETF 총보수 0.5%/년 가정입니다.\n")

    a("## 8. 해석 시 주의\n")
    a("- 규칙 7개와 임계값(5/10%, 10/20%, 30/40%, 6/12개월, 1.5/3σ)은 결과를 보기 전 고정했지만, 사용자가 제시한 숫자 주변의 소수 후보일 뿐 최적값을 찾은 것이 아닙니다. 결과를 보고 숫자를 다시 고르면 그 숫자는 이 표본에 맞춰진 값이 됩니다.")
    a("- 표본은 1999~2026년 한 번의 역사입니다. 큰 하락은 닷컴·금융위기·코로나·2022 정도로 몇 번뿐이라 규칙 간 차이는 이 몇 번의 사건에 크게 좌우됩니다.")
    a("- 원화 기준 결과에는 환율 효과가 섞여 있습니다. 위기 때 원화 약세가 원화 환산 낙폭을 줄인 구간이 있어, 신호(원화 가격 기준)도 달러 지수와 다르게 발동합니다.")
    a("- 국내 ETF 실제 가격(괴리율·추적오차·분배금 과세 처리), 세법·ISA 제도 변경, 개인 상황(중도 인출 등)은 반영되지 않았습니다.")
    a("- 과거 결과가 미래 결과를 보장하지 않습니다.")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--monthly", type=float, default=250_000)
    ap.add_argument("--cash-rate", type=float, default=0.0)
    ap.add_argument("--out", type=Path, default=ROOT / "reports")
    a = ap.parse_args()
    res = run(a.monthly, a.cash_rate)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "isa_dca_backtest.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    (a.out / "isa_dca_backtest.md").write_text(render(res), encoding="utf-8")
    for name, r in res["full"].items():
        print(f"{name:20s} final={r['final_pre_tax']:,.0f} xirr={r['xirr']:.4f} dips={r['dip_deployments']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
