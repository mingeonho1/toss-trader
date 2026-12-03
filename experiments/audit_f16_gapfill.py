"""감사: F16 토스 공백 채우기(scripts/paperlab_run.py::_toss_gap_rows) 반박 시도.

네트워크 없음. 가짜 토스 클라이언트 + 임시 캐시로
  A) 공백 안 배당, B) 공백 안 2:1 분할, C) Nasdaq 중단(stopped) 시 gap_full_failed 은폐
를 재현한다. 대상 코드는 수정하지 않는다.

실행: .venv/bin/python experiments/audit_f16_gapfill.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import paperlab_run as pr  # noqa: E402
from toss_trader import histdata  # noqa: E402

CUTOFF = date(2026, 11, 27)
SEAM = "2026-09-23"


def bdays(a: date, b: date) -> list[str]:
    out, d = [], a
    while d <= b:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


class FakeToss:
    def __init__(self, adj: dict[str, float]) -> None:
        self.adj = adj

    def get_candles(self, symbol, interval="1d", count=100, before=None, adjusted=True):
        ds = sorted(self.adj)[-count:]
        return {"candles": [{"timestamp": f"{d}T00:00:00-05:00", "openPrice": self.adj[d],
                             "highPrice": self.adj[d], "lowPrice": self.adj[d],
                             "closePrice": self.adj[d], "volume": 1} for d in ds],
                "nextBefore": None}


def _px(cache: Path) -> dict[str, float]:
    rows = json.loads((cache / "X.json").read_text())["rows"]
    return {c.dt.isoformat(): c.close for c in histdata.rows_to_candles("X", rows, adjusted=True)}


def scenario(name: str, raw: dict[str, float], adj_toss: dict[str, float],
             next_raw: tuple[str, float], true_tr: float, a_none: bool = False) -> dict:
    """재감사(끝점 고정): 쓰지 않음(차단)이면 PASS-blocked. 썼으면 캐시 계열 TR·경계 수익률·
    상태 장부(qty×가격) 효과·재실행 멱등을 잰다."""
    with tempfile.TemporaryDirectory() as td:
        cache = Path(td)
        hist = [d for d in sorted(raw) if d <= SEAM]
        rows = [{"d": d, "o": raw[d], "h": raw[d], "l": raw[d], "c": raw[d], "v": 1,
                 "a": None if a_none else raw[d]} for d in hist]
        (cache / "X.json").write_text(json.dumps({"symbol": "X", "rows": rows}))
        before = (cache / "X.json").read_bytes()
        px_old = _px(cache)                               # 장부가 마지막으로 마크한 가격 계열
        with mock.patch.object(pr, "HIST_CACHE", cache), \
                mock.patch.object(pr, "_fetch_full", return_value=None):
            st: dict = {}
            pr._polite_refresh([("X", "stocks")], client=FakeToss(adj_toss), cutoff=CUTOFF,
                               sleep=lambda s: None, gap_fill=True, stats=st)
            if (cache / "X.json").read_bytes() == before:
                return {"scenario": name, "outcome": "BLOCKED(no write)",
                        "reason": st["full_failed_reasons"].get("X")}
            snap = (cache / "X.json").read_text()
            st2: dict = {}                                 # 재실행 멱등(캐시 신선 → 공백 경로 없음)
            with mock.patch.object(pr.histdata, "fetch_nasdaq_recent", return_value=[]):
                pr._polite_refresh([("X", "stocks")], client=None, cutoff=CUTOFF,
                                   sleep=lambda s: None, gap_fill=True, stats=st2)
            rows2 = json.loads((cache / "X.json").read_text())["rows"]
            idem = rows2 == json.loads(snap)["rows"]
            nd, nc = next_raw
            pr._merge_rows("X", [{"d": nd, "o": nc, "h": nc, "l": nc, "c": nc, "v": 1, "a": nc,
                                  "src": "toss"}])
            px = _px(cache)
        ds = sorted(px)
        i_end = ds.index(CUTOFF.isoformat())
        first_gap = ds[ds.index(SEAM) + 1]
        boundary = px[ds[i_end + 1]] / px[ds[i_end]] - 1
        total = px[ds[-1]] / px[SEAM] - 1
        # 상태 장부: seam 에 old 스케일 가격으로 마크된 qty 를 새 캐시로 마크
        book_first = px[first_gap] / px_old[SEAM] - 1
        true_first = adj_toss[first_gap] / adj_toss[SEAM] - 1
        return {"scenario": name, "outcome": "WRITTEN", "full_toss": st["full_toss"],
                "k": round(st["full_toss_detail"][0]["k"], 4),
                "boundary_ret": round(boundary, 4), "cache_TR": round(total, 4),
                "true_TR": round(true_tr, 4), "cache_err": round(total - true_tr, 4),
                "held_book_first_ret": round(book_first, 4), "true_first_ret": round(true_first, 4),
                "held_book_err": round(book_first - true_first, 4), "rerun_idempotent": idem}


def main() -> None:
    days = bdays(date(2026, 9, 1), CUTOFF)
    nxt = "2026-11-30"
    # A) 가격 100 고정, 10-15 배당락 $1 → 원시 99. 토스 adjusted: 배당 전 행 ×0.99.
    raw_a = {d: (100.0 if d < "2026-10-15" else 99.0) for d in days}
    adj_a = {d: (v * 0.99 if d < "2026-10-15" else v) for d, v in raw_a.items()}
    # B) 2:1 분할 10-15, 가격 불변(경제적으로). 토스 adjusted: 분할 전 행 ÷2.
    raw_b = {d: (100.0 if d < "2026-10-15" else 50.0) for d in days}
    adj_b = {d: (v / 2 if d < "2026-10-15" else v) for d, v in raw_b.items()}
    # B2) 8:7 분할(k=1.143 < 허용 0.15) — 통과 시 끝점 고정이 분할도 정확히 잇는지
    raw_b2 = {d: (100.0 if d < "2026-10-15" else 87.5) for d in days}
    adj_b2 = {d: (v * 0.875 if d < "2026-10-15" else v) for d, v in raw_b2.items()}
    res = [scenario("A_dividend_1pct", raw_a, adj_a, (nxt, 99.0), 0.0),
           scenario("A_dividend_1pct_a_None", raw_a, adj_a, (nxt, 99.0), 0.0, a_none=True),
           scenario("B_split_2for1", raw_b, adj_b, (nxt, 50.0), 0.0),
           scenario("B2_split_8for7", raw_b2, adj_b2, (nxt, 87.5), 0.0)]
    # C) 중단 은폐: 첫 심볼(신선) Nasdaq 실패 → stopped, 둘째(정체) 미검사 → gap_full_failed=0
    with tempfile.TemporaryDirectory() as td:
        cache = Path(td) / "hist"
        cache.mkdir()
        fresh = [{"d": d, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1, "a": 1} for d in days]
        stale = [r for r in fresh if r["d"] <= SEAM]
        (cache / "F.json").write_text(json.dumps({"rows": fresh}))
        (cache / "S.json").write_text(json.dumps({"rows": stale}))
        status = Path(td) / "_universe_refresh.json"
        with mock.patch.object(pr, "HIST_CACHE", cache), \
                mock.patch.object(pr, "UNIVERSE_REFRESH_STATUS", status), \
                mock.patch.object(pr, "_universe_refresh_pairs",
                                  return_value=[("F", "stocks"), ("S", "stocks")]), \
                mock.patch.object(pr, "_hibeta_cached", return_value=[]), \
                mock.patch.object(pr, "_cached_universe", return_value=[]), \
                mock.patch.object(pr, "_live_client_cutoff", return_value=(None, CUTOFF)), \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent",
                                  side_effect=RuntimeError("HTTP 429")), \
                mock.patch.object(pr.time, "sleep"):
            pr.run_universe_refresh(mock.Mock(offline=False))
            s = json.loads(status.read_text())
            notice = pr._universe_refresh_notice()
        res.append({"scenario": "C_stopped_masks_stale", "status": s, "notice": notice})
    for r in res:
        print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
