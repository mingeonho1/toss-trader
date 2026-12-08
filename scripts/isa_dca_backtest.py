#!/usr/bin/env python3
"""ISA 월 적립: DCA vs 하락 추가매수 규칙 백테스트 → reports/isa_dca_backtest.{md,json}.

연구 전용(브로커 API·주문 없음). 데이터: SPY/QQQ 수정종가(총수익) + FRED DEXKOUS.
    python scripts/isa_dca_backtest.py [--monthly 250000] [--cash-rate 0.0] [--out reports]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from dataclasses import replace
from datetime import date, datetime, timezone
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


ETF_CACHE = ROOT / "data" / "etf_cache"      # gitignore: /data/
UA = "Mozilla/5.0"
ETFS = (("TIGER 미국S&P500", "360750.KS", "spx"), ("TIGER 미국나스닥100", "133690.KS", "ndx"),
        ("KODEX 미국S&P500", "379800.KS", "spx"), ("KODEX 미국나스닥100", "379810.KS", "ndx"))
COMMON_SINCE = date(2021, 4, 9)               # 4개 ETF 모두 존재하는 첫 거래일


def fetch_yahoo(sym: str, refresh: bool = False) -> dict:
    """Yahoo v8 chart 원본 JSON(일봉·배당 이벤트). curl, 호출 사이 sleep, data/etf_cache 캐시."""
    path = ETF_CACHE / f"{sym}.json"
    if refresh or not path.exists():
        ETF_CACHE.mkdir(parents=True, exist_ok=True)
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
               f"?period1=0&period2={int(time.time())}&interval=1d&events=div%2Csplits")
        subprocess.run(["curl", "-sf", "-A", UA, "-o", str(path), url], check=True, timeout=90)
        time.sleep(3)
    return json.loads(path.read_text())


def yahoo_series(sym: str, adjusted: bool = True) -> tuple[list[date], list[float], dict]:
    """일봉 날짜는 현지 날짜(timestamp + gmtoffset, +12h 로 반올림). histdata 파서는 미국 동부 날짜로 바꿔 한국 종목에 쓰면 하루 밀리고, KRW=X 는 일부 봉이 전날 23:00 UTC 로 찍혀 일요일이 나온다."""
    data = fetch_yahoo(sym)
    res = data["chart"]["result"][0]
    meta = res["meta"]
    off = meta.get("gmtoffset") or 0
    q = res["indicators"]["quote"][0]["close"]
    adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose")
    ds, px = [], []
    for i, t in enumerate(res["timestamp"]):
        c = q[i]
        if c is None:
            continue
        a = adj[i] if (adjusted and adj and adj[i] is not None) else None
        ds.append(datetime.fromtimestamp(t + off + 12 * 3600, timezone.utc).date())   # +12h: 전날 23:00 UTC 로 찍힌 FX 봉도 당일로
        px.append(float(a if a is not None else c))
    n_div = len((res.get("events") or {}).get("dividends") or {})
    return (ds, px, {"symbol": sym, "name": meta.get("longName") or meta.get("shortName"),
                     "currency": meta.get("currency"), "first": ds[0].isoformat(), "last": ds[-1].isoformat(),
                     "n": len(ds), "adjclose": bool(adj), "n_dividend_events": n_div})


def load_market(ter: float = m.TER) -> tuple[m.Market, dict]:
    spy = histdata.load_symbol("SPY")
    qqq = histdata.load_symbol("QQQ")
    fx_fred = histdata.load_fred("DEXKOUS")
    ydates, yvals, _ = yahoo_series("KRW=X", adjusted=False)
    fx_pairs, splice = m.splice_series([(c.dt, c.close) for c in fx_fred], list(zip(ydates, yvals)))
    qd = {c.dt: c.close for c in qqq}
    sd = {c.dt: c.close for c in spy}
    fx_end = fx_pairs[-1][0]
    dates = sorted(d for d in sd if d in qd and fx_pairs[0][0] <= d <= fx_end)
    fxv = m.ffill_on(dates, [d for d, _ in fx_pairs], [v for _, v in fx_pairs])
    fx_set = {d for d, _ in fx_pairs}
    spx = m.fee_adjust([sd[d] * f for d, f in zip(dates, fxv)], m.US_ER["SPY"], ter)
    ndx = m.fee_adjust([qd[d] * f for d, f in zip(dates, fxv)], m.US_ER["QQQ"], ter)
    mk = m.build_market(dates, spx, ndx)
    meta = {"first": dates[0].isoformat(), "last": dates[-1].isoformat(), "n_days": len(dates),
            "fx_ffilled_days": sum(1 for d in dates if d not in fx_set),
            "spy_last": spy[-1].dt.isoformat(), "fx_last": fx_end.isoformat(),
            "fx_fred_last": fx_fred[-1].dt.isoformat(), "fx_splice": splice}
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


def short_runs(mk: m.Market, monthly: float, cash_rate: float) -> dict:
    """전체 GRID 를 mk 위에서: 전체 기간 + 롤링 3/5년 요약 + 사전 기준 순위."""
    fs = first_start(mk)
    full = full_runs(mk, monthly, cash_rate=cash_rate)
    roll = {y: m.rolling_summary(m.rolling(mk, m.GRID, monthly, y, first_ms=fs, cash_rate=cash_rate))
            for y in (3, 5)}
    ranking = m.rank_rules(m.rank_metrics(full, roll[5], roll[3]))
    return {"start": mk.dates[fs].isoformat(), "end": mk.dates[-1].isoformat(),
            "n_months": full["DCA"]["months"], "full": full,
            "rolling": {f"{y}y": v for y, v in roll.items()}, "ranking": ranking}


def etf_validation(mk: m.Market, monthly: float, cash_rate: float) -> dict:
    series, info = {}, []
    for label, sym, kind in ETFS:
        d, px, meta = yahoo_series(sym)
        series[sym] = (d, px)
        meta["label"], meta["kind"] = label, kind
        info.append(meta)
    track = []
    usd = {"spx": histdata.load_symbol("SPY"), "ndx": histdata.load_symbol("QQQ")}
    fxd, fxv, _ = yahoo_series("KRW=X", adjusted=False)
    for label, sym, kind in ETFS:
        d, px = series[sym]
        proxy = mk.spx if kind == "spx" else mk.ndx
        for window, since in (("상장 이후 전체", None), (f"{COMMON_SINCE} 이후(4종 공통)", COMMON_SINCE)):
            keep = [i for i, x in enumerate(d) if since is None or x >= since]
            ad, ap = [d[i] for i in keep], [px[i] for i in keep]
            row = {"label": label, "symbol": sym, "window": window}
            for key, strict, step in (("daily_prev_us", True, 1), ("daily_same_date", False, 1),
                                      ("weekly_prev_us", True, 5)):
                row[key] = m.tracking_stats(ad, ap, mk.dates, proxy, strict, step)
            # 시각 정렬 대용: 한국 거래일 t 의 값 = 직전 미국 종가(USD, 수정종가) × t 이하 마지막 KRW=X 종가, 보수 동일 차감
            uc = usd[kind]
            u = m.asof_values([c.dt for c in uc], [c.close for c in uc], ad, True)
            f = m.asof_values(fxd, fxv, ad, False)
            ok = [i for i in range(len(ad)) if u[i] is not None and f[i] is not None]
            er = m.US_ER["SPY" if kind == "spx" else "QQQ"]
            al = m.fee_adjust([u[i] * f[i] for i in ok], er, m.TER)
            ad2, ap2 = [ad[i] for i in ok], [ap[i] for i in ok]
            row["daily_fx_aligned"] = m.tracking_stats(ad2, ap2, ad2, al, False, 1)
            row["weekly_fx_aligned"] = m.tracking_stats(ad2, ap2, ad2, al, False, 5)
            track.append(row)
    # 실제 TIGER(S&P500 70 / 나스닥100 30) 가격으로 전 규칙 재실행
    sd, sp = series["360750.KS"]
    nd, npx = series["133690.KS"]
    smap, nmap = dict(zip(sd, sp)), dict(zip(nd, npx))
    common = [x for x in sd if x in nmap]
    real = m.build_market(common, [smap[x] for x in common], [nmap[x] for x in common])
    k = next(i for i, x in enumerate(mk.dates) if x >= common[0])
    proxy_short = m.build_market(mk.dates[k:], mk.spx[k:], mk.ndx[k:])
    R, P = short_runs(real, monthly, cash_rate), short_runs(proxy_short, monthly, cash_rate)
    names = list(R["full"])
    fin = lambda S: [S["full"][n]["final_pre_tax"] / S["full"]["DCA"]["final_pre_tax"] for n in names]
    pos = lambda S: dict(S["ranking"])
    stab = {"spearman_final_vs_dca": m.spearman(fin(R), fin(P)),
            "spearman_rank_rules": m.spearman([pos(R)[n] for n in names], [pos(P)[n] for n in names]),
            "top6_real": [n for n, _ in R["ranking"][:6]], "top6_proxy": [n for n, _ in P["ranking"][:6]]}
    return {"etfs": info, "tracking": track, "real": R, "proxy_same_period": P, "stability": stab,
            "dividends_included": all(i["adjclose"] for i in info),
            "real_period": {"first": common[0].isoformat(), "last": common[-1].isoformat(), "n_days": len(common)}}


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
    ev = etf_validation(mk, monthly, cash_rate)
    r5, r3 = roll["5y"]["summary"], roll["3y"]["summary"]
    metrics = m.rank_metrics(full, r5, r3)
    worst_period = {r.name: min(p["results"][r.name]["final_pre_tax"] / p["results"]["DCA"]["final_pre_tax"] - 1
                                for p in periods) for r in m.GRID}
    round2 = {"names": list(m.ROUND2_NAMES), "criteria": [list(c) for c in m.RANK_CRITERIA],
              "metrics": metrics, "ranking": m.rank_rules(metrics), "worst_crisis_vs_dca": worst_period}
    return {
        "round2": round2, "etf_validation": ev,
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
    x = 0.0 if abs(x) < 1e-12 else x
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
    a("사전등록: 아래 규칙과 상수는 결과를 보기 전에 `src/toss_trader/isa_dca.py` 의 `GRID` 로 고정했습니다. "
      "처음 7개(DCA 포함)는 1차, `_MW1~3` 9개는 2차(2026-12-08 사용자 요청, 결과를 보기 전에 추가)입니다.\n")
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
    sp = D["fx_splice"]
    a(f"- 환율: FRED DEXKOUS(원/달러 일별 정오 매입률)를 {sp['primary_last']}까지 쓰고, 그 이후 {sp['n_appended']}일"
      f"({sp['appended_first']} ~ {sp['appended_last']})은 Yahoo `KRW=X` 일봉 종가로 이어붙였습니다(수준 보정 없음). "
      f"겹치는 최근 90일({sp['overlap_n']}일)에서 KRW=X / DEXKOUS 평균 비율은 {sp['overlap_mean_ratio']:.4f}였습니다. "
      f"미국 거래일에 맞추고 환율 휴일은 직전값으로 채움({D['fx_ffilled_days']}일). 분석 종료일은 {D['last']}입니다.")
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
    a("- 규칙과 임계값(5/10%, 10/20%, 30/40%, 1/2/3/6/12개월, 1.5/3σ)은 결과를 보기 전 고정했지만, 사용자가 제시한 숫자 주변의 소수 후보일 뿐 최적값을 찾은 것이 아닙니다. 결과를 보고 숫자를 다시 고르면 그 숫자는 이 표본에 맞춰진 값이 됩니다.")
    a("- 표본은 1999~2026년 한 번의 역사입니다. 큰 하락은 닷컴·금융위기·코로나·2022 정도로 몇 번뿐이라 규칙 간 차이는 이 몇 번의 사건에 크게 좌우됩니다.")
    a("- 원화 기준 결과에는 환율 효과가 섞여 있습니다. 위기 때 원화 약세가 원화 환산 낙폭을 줄인 구간이 있어, 신호(원화 가격 기준)도 달러 지수와 다르게 발동합니다.")
    a("- 본 시뮬레이션(1~9장)에는 국내 ETF 실제 가격(괴리율·추적오차·분배금 과세 처리), 세법·ISA 제도 변경, 개인 상황(중도 인출 등)이 반영되지 않았습니다. 10장이 실제 가격과의 차이를 측정한 부분입니다.")
    a("- 과거 결과가 미래 결과를 보장하지 않습니다.")
    render_round2(res, a)
    return "\n".join(L) + "\n"


def render_round2(res: dict, a) -> None:
    F, R2, EV = res["full"], res["round2"], res["etf_validation"]
    dca = F["DCA"]
    r3, r5 = res["rolling"]["3y"]["summary"], res["rolling"]["5y"]["summary"]
    per = {p["label"]: p["results"] for p in res["periods"]}
    # ── 9장 ──
    a("\n## 9. 2차: 짧은 대기(1~3개월)\n")
    a("2026-12-08 사용자 요청으로 결과를 보기 전에 추가한 규칙입니다. 낙폭 단계(5%/10%)와 투입 비율(30%/40%)은 기존과 같고 최대 대기만 1/2/3개월입니다. "
      "`_MW1` 은 입금일마다 현금 전액을 매수하므로 매월 즉시 매수와 같은 동작이며(낙폭 단계가 발동할 현금이 남지 않음), DCA와 같은 결과가 나오는 것이 정상입니다.\n")
    names = ["DCA"] + R2["names"]
    a("| 전략 | 최종(세전) | DCA 대비 | XIRR | 자산 MDD | 평균 현금비중 | 최대 현금비중 | 하락투입 | 최대대기 투입 | 롤링3y 승률 | 롤링5y 승률 | 롤링5y 중앙값 | 롤링5y 하위5% |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in names:
        r = F[n]
        s3, s5 = r3.get(n), r5.get(n)
        a(f"| {n} | {won(r['final_pre_tax'])} | {pct(r['final_pre_tax'] / dca['final_pre_tax'] - 1, 2)} | {pp(r['xirr'], 2)} | "
          f"{pp(r['mdd_wealth'])} | {pp(r['avg_cash_ratio'])} | {pp(r['max_cash_ratio'])} | {r['dip_deployments']} | "
          f"{r['maxwait_deployments']} | {pp(s3['win_rate'], 0) if s3 else '—'} | {pp(s5['win_rate'], 0) if s5 else '—'} | "
          f"{pct(s5['median_excess_pct'], 2) if s5 else '—'} | {pct(s5['p5_excess_pct'], 2) if s5 else '—'} |")
    a("\n위기 구간별 DCA 대비 최종자산(6장과 같은 방식)\n")
    labels = [p["label"] for p in res["periods"]]
    a("| 전략 | " + " | ".join(labels) + " |")
    a("|---|" + "---|" * len(labels))
    for n in names:
        a(f"| {n} | " + " | ".join(pct(per[l][n]["final_pre_tax"] / per[l]["DCA"]["final_pre_tax"] - 1, 2) for l in labels) + " |")
    a("")
    # ── 10장 ──
    a("## 10. 실제 국내 ETF 검증(추적오차, 실제 가격 결과)\n")
    a("데이터: Yahoo chart API 일봉(curl, 원화 종가). 캐시 `data/etf_cache/`(gitignore). 티커와 종목명은 API 메타에서 확인했습니다.\n")
    a("| 종목 | 티커 | API 종목명 | 첫 일자 | 마지막 | 일수 | 수정종가 | 분배금 이벤트 |")
    a("|---|---|---|---|---|---|---|---|")
    for e in EV["etfs"]:
        a(f"| {e['label']} | {e['symbol']} | {e['name']} | {e['first']} | {e['last']} | {e['n']} | "
          f"{'있음' if e['adjclose'] else '없음'} | {e['n_dividend_events']} |")
    a("")
    if EV["dividends_included"]:
        a("수정종가(adjclose)가 있어 분배금 재투자 총수익 기준으로 계산했습니다(분배금 제외 표 없음). 분배금에 붙는 배당소득세는 수정종가에 반영되지 않았을 수 있습니다.\n")
    else:
        a("수정종가가 없는 종목이 있어 해당 표는 분배금이 제외된 가격수익률 기준입니다.\n")
    a("### 10-1. 대용(미국 ETF 총수익 × 원/달러, 보수 차감) 대비 실제 ETF\n")
    a("한국 ETF는 한국 장 마감 가격이고 대용은 미국 종가 기준이라 날짜가 어긋납니다. `전일 미국` 은 한국 거래일 t 에 t 이전 마지막 미국 거래일 값을 맞춘 것(한국 종가가 전일 미국 종가를 반영한다는 전제), "
      "`동일 날짜` 는 t 이하 마지막 미국 거래일 값을 맞춘 것입니다. `FX 정렬` 은 대용 가격을 '직전 미국 종가(USD) × t 이하 마지막 Yahoo KRW=X 종가'로 다시 만들어 환율 시각 차이를 줄인 비교입니다. 추적오차 = 수익률 차이(로그)의 표준편차 × √252(주간은 5거래일 수익률, √(252/5)). 누적 갭 = (1+실제 누적)/(1+대용 누적) − 1.\n")
    a("| 종목 | 구간 | 일수 | 추적오차 일간(전일 미국) | 추적오차 일간(동일 날짜) | 추적오차 주간(전일 미국) | 추적오차 일간(FX 정렬) | 추적오차 주간(FX 정렬) | 상관 일간(전일 미국) | 상관 일간(동일 날짜) | 상관 주간 | 상관 일간(FX 정렬) | 누적 실제 | 누적 대용 | 누적 갭 | 연환산 갭 |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in EV["tracking"]:
        d, s_, w = t["daily_prev_us"], t["daily_same_date"], t["weekly_prev_us"]
        fa, fw = t["daily_fx_aligned"], t["weekly_fx_aligned"]
        a(f"| {t['label']} | {t['window']}: {d['start']} ~ {d['end']} | {d['n']} | {pp(d['te_annual'], 2)} | "
          f"{pp(s_['te_annual'], 2)} | {pp(w['te_annual'], 2)} | {pp(fa['te_annual'], 2)} | {pp(fw['te_annual'], 2)} | "
          f"{d['corr']:.4f} | {s_['corr']:.4f} | {w['corr']:.4f} | {fa['corr']:.4f} | "
          f"{pct(d['cum_actual'])} | {pct(d['cum_proxy'])} | {pct(d['cum_gap'], 2)} | {pct(d['ann_gap'], 2)} |")
    a("\n일간 추적오차는 12~30%로 크게 나왔는데, 한국 종가(15:30 KST)와 미국 종가·환율 기준 시각이 달라 생기는 타이밍 잡음이 대부분으로 보입니다. "
      "FX 정렬로도 일간 상관이 0.70~0.74에 머물렀고 주간(5거래일)에서는 상관 0.91~0.95, 추적오차 5~7%였습니다. "
      "누적 갭은 실제 보수(대용은 총보수 0.07%/년 가정), 분배금 처리(수정종가의 분배금 재투자 가정과 실제 세금), 환율 시각 차이가 섞인 값입니다.\n")
    RP, PP, ST = EV["real"], EV["proxy_same_period"], EV["stability"]
    rp = EV["real_period"]
    a("### 10-2. 실제 TIGER 가격으로 전 규칙 재실행\n")
    a(f"TIGER 미국S&P500(360750) 70% / TIGER 미국나스닥100(133690) 30%, 두 종목이 모두 있는 {rp['first']} ~ {rp['last']}({rp['n_days']}거래일). "
      f"시뮬레이션 시작 {RP['start']}(변동성 63거래일 준비 후 첫 월초), 입금 {RP['n_months']}회. 가격은 수정종가(분배금 재투자 총수익)이며 한국 거래일 기준입니다. "
      "같은 기간 대용은 위 구간으로 잘라 처음부터 다시 계산했습니다(고점·변동성 신호도 이 구간 안에서만). 롤링 창은 5년 창이 소수라 순위가 불안정합니다.\n")
    a("| 전략 | 실제 최종 DCA 대비 | 실제 XIRR | 실제 MDD | 실제 순위 | 실제 롤링3y 승률 | 실제 롤링5y 중앙값 | 대용 최종 DCA 대비 | 대용 XIRR | 대용 MDD | 대용 순위 |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    pr, pq = dict(RP["ranking"]), dict(PP["ranking"])
    for n in RP["full"]:
        x, y = RP["full"][n], PP["full"][n]
        sx3, sx5 = RP["rolling"]["3y"].get(n), RP["rolling"]["5y"].get(n)
        a(f"| {n} | {pct(x['final_pre_tax'] / RP['full']['DCA']['final_pre_tax'] - 1, 2)} | {pp(x['xirr'], 2)} | {pp(x['mdd_wealth'])} | "
          f"{pr[n]} | {pp(sx3['win_rate'], 0) if sx3 else '—'} | {pct(sx5['median_excess_pct'], 2) if sx5 else '—'} | "
          f"{pct(y['final_pre_tax'] / PP['full']['DCA']['final_pre_tax'] - 1, 2)} | {pp(y['xirr'], 2)} | {pp(y['mdd_wealth'])} | {pq[n]} |")
    a(f"\n순위는 11장의 사전 기준(이 짧은 구간 값으로 계산)입니다. 롤링 3y/5y 창 수: 실제 {RP['rolling']['3y']['DIP_ONLY_5_10']['n_windows']}/{RP['rolling']['5y']['DIP_ONLY_5_10']['n_windows']}개, "
      f"대용 {PP['rolling']['3y']['DIP_ONLY_5_10']['n_windows']}/{PP['rolling']['5y']['DIP_ONLY_5_10']['n_windows']}개. 창끼리 크게 겹칩니다.\n")
    a("### 10-3. 순위 안정성(실제 vs 같은 기간 대용)\n")
    a(f"- 규칙별 최종자산(DCA 대비) 스피어만 순위상관: {ST['spearman_final_vs_dca']:.3f}")
    a(f"- 사전 기준 순위의 스피어만 순위상관: {ST['spearman_rank_rules']:.3f}")
    a(f"- 상위 6개(실제): {', '.join(ST['top6_real'])}")
    a(f"- 상위 6개(대용): {', '.join(ST['top6_proxy'])}\n")
    # ── 11장 ──
    a("## 11. 종합 순위(사전 기준)\n")
    a("기준은 2차 규칙을 추가하면서 결과를 보기 전에 `isa_dca.py` 의 `RANK_CRITERIA` 로 고정했습니다. 사전식 비교이며, "
      "현재 묶음에서 가장 좋은 값과의 차이가 허용오차 이내이면 동률로 보고 다음 기준으로 넘어갑니다.\n")
    a("| 순서 | 기준 | 방향 | 허용오차 |")
    a("|---|---|---|---|")
    desc = {"med5y": "(a) 롤링 5년 창 DCA 대비 최종자산 초과 중앙값", "win3y": "(b) 롤링 3년 창 중 DCA를 이긴 비율",
            "p5_5y": "(c) 롤링 5년 초과 하위 5%", "xirr": "(d) 전체 기간 XIRR(세전)", "mdd": "(e) 자산 MDD"}
    for i, (k, hi, tol) in enumerate(R2["criteria"], 1):
        a(f"| {i} | {desc[k]} | {'높을수록' if hi else '낮을수록'} | {tol * 100:g}%p |")
    a("\nDCA는 자기 자신과의 비교에서 초과 0, 승률 0(엄격히 이기지 못함)으로 둡니다. `_MW1` 규칙도 DCA와 같은 동작이라 같은 값이 나오며, 동률이면 이름순입니다. "
      "허용오차 묶음은 최상위 값 기준이라 전이적으로 이어지지 않습니다.\n")
    a("'가장 나쁜 경우' 열: 롤링 5년 창 중 DCA 대비 최악 초과수익(시작월) / 4개 위기 구간 중 DCA 대비 최악 / 전체 기간 자산 MDD.\n")
    a("| 순위 | 전략 | (a) 5y 초과 중앙값 | (b) 3y 승률 | (c) 5y 하위5% | (d) XIRR | (e) 자산 MDD | 최악 5y 창 | 최악 위기 구간 |")
    a("|---|---|---|---|---|---|---|---|---|")
    M = R2["metrics"]
    for n, rk in R2["ranking"]:
        x = M[n]
        s5 = r5.get(n)
        worst5 = f"{pct(s5['min_excess_pct'], 2)} ({s5['min_start'][:7]})" if s5 else "0.00% (—)"
        a(f"| {rk} | {n} | {pct(x['med5y'], 2)} | {pp(x['win3y'], 0)} | {pct(x['p5_5y'], 2)} | {pp(x['xirr'], 2)} | "
          f"{pp(x['mdd'])} | {worst5} | {pct(R2['worst_crisis_vs_dca'][n], 2)} |")
    a("\n이 순위는 과거 한 표본에서 사전 기준을 적용한 결과이며, 기준 자체(어떤 항목을 먼저 보는지)에 따라 순서가 달라집니다. "
      "DCA와 같은 동작의 규칙이 상위에 있다는 것은 다른 규칙이 DCA보다 낮은 값을 보였다는 뜻입니다.\n")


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
