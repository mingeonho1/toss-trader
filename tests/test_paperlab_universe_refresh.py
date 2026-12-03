"""F15(결정 2026-11-28 D6) — 페이퍼 랩 유니버스 갱신 분리 · 스윙 ETF 제외.

(a) 유니버스 갱신 목록: hibeta → mom → swing 순, 중복 없음, 코어(_refresh_pairs) 40개와 비중복, 상한.
(b) --refresh-universe-only: 갱신만 하고 장부(state.json)·리더보드는 건드리지 않음. offline 이면 네트워크 없음.
(d) SWING_EXCLUDE(R4 ETF 누출 25종)가 스윙 유니버스에서 빠짐.
네트워크 없음(_polite_refresh·토스 클라이언트는 목으로 대체). 표준 라이브러리(unittest)만.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import paperlab_run as pr  # noqa: E402
from toss_trader.errors import RateLimitError, TossAPIError  # noqa: E402


class _TmpCache(unittest.TestCase):
    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(self._td.name)
        self.cache = self.tmp / "hist"
        self.cache.mkdir()
        p = mock.patch.object(pr, "HIST_CACHE", self.cache)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(self._td.cleanup)

    def touch(self, *syms: str) -> None:
        for s in syms:
            (self.cache / f"{s}.json").write_text('{"rows": []}', encoding="utf-8")


class UniverseRefreshPairsTest(_TmpCache):
    def test_order_dedupe_and_core_exclusion(self) -> None:
        hib = [f"H{i:02d}" for i in range(50)]
        self.touch("QQQ", "TQQQ", "MSTR", "COIN", *hib)
        core = {s for s, _ in pr._refresh_pairs(hib)}
        self.assertEqual(len(core), pr.MAX_REFRESH)                # 코어 40 은 그대로(H00..H35)
        pairs = pr._universe_refresh_pairs(hib, ["AAPL", "H40", "MSFT"], ["MSFT", "ZZZ", "H01"])
        syms = [s for s, _ in pairs]
        self.assertEqual(syms, [f"H{i:02d}" for i in range(36, 50)] + ["AAPL", "MSFT", "ZZZ"])
        self.assertEqual(len(syms), len(set(syms)))                # 중복 없음
        self.assertFalse(core & set(syms))                         # 코어와 비중복
        self.assertEqual({a for _, a in pairs}, {"stocks"})

    def test_cap(self) -> None:
        with mock.patch.object(pr, "MAX_UNIVERSE_REFRESH", 5):
            pairs = pr._universe_refresh_pairs([], [f"M{i}" for i in range(10)], [])
        self.assertEqual([s for s, _ in pairs], [f"M{i}" for i in range(5)])
        self.assertEqual(pr.MAX_REFRESH, 40)                       # 코어 상한 불변


class RefreshUniverseOnlyTest(_TmpCache):
    def setUp(self) -> None:
        super().setUp()
        self.books = self.tmp / "paperlab"
        (self.books / "hot_rvol_swing").mkdir(parents=True)
        self.state = self.books / "hot_rvol_swing" / "state.json"
        self.state.write_text('{"last_date": "2026-11-27", "equity": [["2026-11-27", 1000.0, 36.0]]}',
                              encoding="utf-8")
        self.board = self.tmp / "paperlab_latest.md"
        for name, val in (("PAPERLAB_DIR", self.books), ("LEADERBOARD", self.board)):
            p = mock.patch.object(pr, name, val)
            p.start()
            self.addCleanup(p.stop)
        self.touch("QQQ", "TQQQ", "AAPL", "ZZZZ")

    def _run(self, *argv: str) -> mock.MagicMock:
        before = self.state.read_bytes()
        with mock.patch.object(pr, "_polite_refresh", return_value=None) as refresh, \
                mock.patch.object(pr, "_live_client_cutoff", return_value=(None, None)), \
                mock.patch.object(pr, "run_forward", side_effect=AssertionError("ledger advanced")), \
                mock.patch.object(pr, "run_backfill", side_effect=AssertionError("backfill ran")):
            self.assertEqual(pr.main(["--refresh-universe-only", *argv]), 0)
        self.assertEqual(self.state.read_bytes(), before)          # 장부 불변
        self.assertFalse(self.board.exists())                      # 리더보드 미작성
        return refresh

    def test_refreshes_without_advancing_ledger(self) -> None:
        refresh = self._run()
        refresh.assert_called_once()
        syms = [s for s, _ in refresh.call_args.args[0]]
        self.assertIn("ZZZZ", syms)                                # 스윙 전용 종목
        self.assertNotIn("AAPL", syms)                             # hibeta 앞쪽 = 코어(paperlab 단계 몫)
        self.assertNotIn("QQQ", syms)

    def test_offline_makes_no_refresh(self) -> None:
        self._run("--offline").assert_not_called()


def _rows(*days: str) -> list[dict]:
    return [{"d": d, "o": 1.0, "h": 1.0, "l": 1.0, "c": 1.0, "v": 1.0, "a": 1.0} for d in days]


class PoliteRefreshMitigationTest(_TmpCache):
    """F15 리뷰 완화: 토스 429/403 → Nasdaq 전용, 캐시 구멍 전체 재페치, 집계(빈 응답·미처리 꼬리)."""

    CUTOFF = date(2026, 11, 27)

    def _cache(self, sym: str, last: str) -> None:
        (self.cache / f"{sym}.json").write_text(json.dumps({"symbol": sym, "rows": _rows(last)}),
                                                encoding="utf-8")

    def _toss_error_switches_to_nasdaq(self, exc: Exception) -> None:
        for s in ("A", "B", "C"):
            self._cache(s, "2026-11-25")
        with mock.patch.object(pr.histdata, "fetch_toss_recent", side_effect=exc) as toss, \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent",
                                  return_value=_rows("2026-11-26")) as nas:
            stopped = pr._polite_refresh([("A", "stocks"), ("B", "stocks"), ("C", "stocks")],
                                         client=object(), cutoff=self.CUTOFF, sleep=lambda s: None)
        self.assertIsNone(stopped)
        self.assertEqual(toss.call_count, 1)                       # 첫 429/403 뒤 토스 호출 없음
        self.assertEqual(nas.call_count, 3)

    def test_toss_429_switches_to_nasdaq_only(self) -> None:
        self._toss_error_switches_to_nasdaq(RateLimitError(429, "too-many-requests", "x"))

    def test_toss_403_switches_to_nasdaq_only(self) -> None:
        self._toss_error_switches_to_nasdaq(TossAPIError(403, "access_denied", "x"))

    def test_other_toss_error_keeps_toss(self) -> None:
        for s in ("A", "B"):
            self._cache(s, "2026-11-25")
        with mock.patch.object(pr.histdata, "fetch_toss_recent",
                               side_effect=TossAPIError(500, "internal", "x")) as toss, \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent", return_value=_rows("2026-11-26")):
            pr._polite_refresh([("A", "stocks"), ("B", "stocks")], client=object(),
                               cutoff=self.CUTOFF, sleep=lambda s: None)
        self.assertEqual(toss.call_count, 2)

    def test_gap_fill_uses_full_fetch_for_old_cache(self) -> None:
        self._cache("OLD", "2026-09-22")                           # 창(14일) 밖 → 증분이면 영구 구멍
        self._cache("NEW", "2026-11-25")
        st: dict[str, int] = {}
        with mock.patch.object(pr, "_fetch_full", return_value=[object()]) as full, \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent",
                                  return_value=_rows("2026-11-26")) as nas:
            pr._polite_refresh([("OLD", "stocks"), ("NEW", "stocks")], cutoff=self.CUTOFF,
                               sleep=lambda s: None, gap_fill=True, stats=st)
        full.assert_called_once_with("OLD", force=True)
        self.assertEqual([c.args[0] for c in nas.call_args_list], ["NEW"])
        self.assertEqual((st["full"], st["full_failed"]), (1, 0))

    def test_gap_fill_failure_skips_incremental(self) -> None:
        # 2차 감사 B: 실패 시 증분으로 메우면 영구 중간 구멍 → 증분 금지, 캐시 그대로(다음 실행 재시도).
        self._cache("OLD", "2026-09-22")
        before = (self.cache / "OLD.json").read_bytes()
        st: dict[str, int] = {}
        with mock.patch.object(pr, "_fetch_full", return_value=None), \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent",
                                  return_value=_rows("2026-11-26")) as nas:
            pr._polite_refresh([("OLD", "stocks")], cutoff=self.CUTOFF, sleep=lambda s: None,
                               gap_fill=True, stats=st)
        nas.assert_not_called()
        self.assertEqual(st["full_failed"], 1)
        self.assertEqual((self.cache / "OLD.json").read_bytes(), before)

    def test_no_gap_fill_by_default(self) -> None:
        self._cache("OLD", "2026-09-22")
        with mock.patch.object(pr, "_fetch_full") as full, \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent", return_value=_rows("2026-11-26")):
            pr._polite_refresh([("OLD", "stocks")], cutoff=self.CUTOFF, sleep=lambda s: None)
        full.assert_not_called()                                   # 코어 경로(paperlab 단계)는 불변

    def test_stats_count_empty_and_stop_tail(self) -> None:
        for s in ("A", "B", "C", "D"):
            self._cache(s, "2026-11-25")
        st: dict[str, int] = {}
        side = [[], _rows("2026-11-26"), RuntimeError("429")]
        with mock.patch.object(pr.histdata, "fetch_nasdaq_recent", side_effect=side):
            stopped = pr._polite_refresh([(s, "stocks") for s in "ABCD"], cutoff=self.CUTOFF,
                                         sleep=lambda s: None, stats=st)
        self.assertTrue(stopped and stopped.startswith("C:"))
        self.assertEqual(st["empty"], 1)
        self.assertEqual(st["done"], 3)                            # C 에서 중단 → 미처리 꼬리 C·D


def _candle(d: str, c: float) -> dict:
    return {"timestamp": f"{d}T00:00:00-05:00", "openPrice": c, "highPrice": c * 1.01,
            "lowPrice": c * 0.99, "closePrice": c, "volume": 100}


class _FakeToss:
    """get_candles(before=커서) 페이지네이션 모의: 최신 페이지부터 nextBefore 로 과거 페이지."""

    def __init__(self, pages: list[list[dict]], exc: Exception | None = None) -> None:
        self.pages, self.exc, self.calls = pages, exc, []

    def get_candles(self, symbol, interval="1d", count=100, before=None, adjusted=True):
        self.calls.append({"symbol": symbol, "interval": interval, "count": count,
                           "before": before, "adjusted": adjusted})
        if self.exc is not None:
            raise self.exc
        i = 0 if before is None else int(before)
        nxt = str(i + 1) if i + 1 < len(self.pages) else None
        return {"candles": self.pages[i], "nextBefore": nxt}


class TossGapFillTest(_TmpCache):
    """F16(결정 2026-12-03 D5) + 감사 2026-12-04 재실험: 전체 재페치 실패 → 토스 일봉 공백 채우기
    (끝점 고정 이음매: 공백 행 무스케일·기존 캐시 ×1/k·1/ka, 분할 의심 fail-closed), 실패·정체·중단 노출."""

    CUTOFF = date(2026, 11, 27)

    def setUp(self) -> None:
        super().setUp()
        self.status = self.tmp / "paperlab" / "_universe_refresh.json"
        p = mock.patch.object(pr, "UNIVERSE_REFRESH_STATUS", self.status)
        p.start()
        self.addCleanup(p.stop)
        # 캐시 끝 09-22: c=50, a=49.5 · 토스(adjusted) 09-22=49.5 → k=50/49.5, ka=1.
        rows = _rows("2026-09-19")
        rows.append({"d": "2026-09-22", "o": 50.0, "h": 50.0, "l": 50.0, "c": 50.0, "v": 1.0,
                     "a": 49.5})
        (self.cache / "OLD.json").write_text(json.dumps({"symbol": "OLD", "rows": rows}),
                                             encoding="utf-8")
        self.before = (self.cache / "OLD.json").read_bytes()

    def _refresh(self, client, syms=("OLD",)) -> tuple[dict, list[float]]:
        st: dict = {}
        sleeps: list[float] = []
        with mock.patch.object(pr, "_fetch_full", return_value=None), \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent") as nas, \
                mock.patch.object(pr.histdata, "fetch_toss_recent") as toss_recent:
            stopped = pr._polite_refresh([(s, "stocks") for s in syms], client=client,
                                         cutoff=self.CUTOFF, sleep=sleeps.append,
                                         gap_fill=True, stats=st)
        self.assertIsNone(stopped)
        nas.assert_not_called()                                    # 증분 경로 미사용
        toss_recent.assert_not_called()
        return st, sleeps

    def _cache_rows(self) -> list[dict]:
        return json.loads((self.cache / "OLD.json").read_text(encoding="utf-8"))["rows"]

    def test_fills_gap_end_anchored_seam(self) -> None:
        newer = [_candle("2026-11-26", 66.0), _candle("2026-11-27", 67.0),
                 _candle("2026-11-28", 70.0)]                      # 11-28 > cutoff(미완료) 제외
        older = [_candle("2026-09-19", 45.0), _candle("2026-09-22", 49.5),
                 _candle("2026-09-23", 51.0), _candle("2026-10-15", 60.0)]
        client = _FakeToss([newer, older])
        st, sleeps = self._refresh(client)
        self.assertEqual((st["full_toss"], st["full_failed"], st["full_failed_syms"]), (1, 0, []))
        self.assertEqual([c["before"] for c in client.calls], [None, "1"])   # 캐시 끝까지 페이지
        self.assertTrue(all(c["count"] == 200 and c["adjusted"] for c in client.calls))
        self.assertEqual(sleeps, [pr.REFRESH_SPACING])             # 페이지 사이 정중 간격
        det = st["full_toss_detail"][0]                            # 이음매 보고(재실험 3)
        self.assertEqual((det["sym"], det["overlap"], det["rows"]), ("OLD", "2026-09-22", 4))
        self.assertAlmostEqual(det["k"], 50.0 / 49.5, places=5)
        self.assertAlmostEqual(det["ka"], 1.0)
        rows = self._cache_rows()
        self.assertEqual([r["d"] for r in rows],
                         ["2026-09-19", "2026-09-22", "2026-09-23", "2026-10-15",
                          "2026-11-26", "2026-11-27"])
        self.assertTrue(all(r["d"] <= self.CUTOFF.isoformat() for r in rows))
        # 기존 캐시 전 행 상수배: c ×1/k, a ×1/ka → 겹침일이 토스 값과 일치, 과거 수익률 불변.
        self.assertAlmostEqual(rows[1]["c"], 49.5)
        self.assertAlmostEqual(rows[1]["a"], 49.5)
        self.assertAlmostEqual(rows[0]["c"], 1.0 * 49.5 / 50.0)
        self.assertAlmostEqual(rows[0]["a"], 1.0)
        self.assertAlmostEqual(rows[1]["c"] / rows[0]["c"], 50.0 / 1.0)
        # 공백 행: 토스 adjusted 그대로(a=c), 출처 태그.
        new = rows[2:]
        self.assertTrue(all(r["src"] == "toss_gapfill" for r in new))
        self.assertEqual([r["c"] for r in new], [51.0, 60.0, 66.0, 67.0])
        self.assertTrue(all(r["a"] == r["c"] for r in new))
        self.assertAlmostEqual(new[0]["h"], 51.0 * 1.01)
        self.assertAlmostEqual(new[0]["c"] / rows[1]["c"], new[0]["a"] / rows[1]["a"])  # 이음매 연속

    def test_missing_overlap_counts_failed_and_keeps_cache(self) -> None:
        client = _FakeToss([[_candle("2026-09-23", 102.0), _candle("2026-11-27", 222.0)]])
        st, _ = self._refresh(client)                              # 09-22(겹침일) 없음
        self.assertEqual((st["full_toss"], st["full_failed"], st["full_failed_syms"]),
                         (0, 1, ["OLD"]))
        self.assertEqual(st["full_failed_reasons"], {"OLD": "no_overlap"})
        self.assertEqual((self.cache / "OLD.json").read_bytes(), self.before)

    # ── 감사 스크립트(experiments/audit_f16_gapfill.py) 시나리오 A/B/C ──
    def _audit_scenario(self, raw: dict, adj: dict, next_close: float) -> tuple[dict, dict]:
        seam = "2026-09-23"
        rows = [{"d": d, "o": v, "h": v, "l": v, "c": v, "v": 1, "a": v}
                for d, v in sorted(raw.items()) if d <= seam]
        (self.cache / "X.json").write_text(json.dumps({"symbol": "X", "rows": rows}),
                                           encoding="utf-8")
        before = (self.cache / "X.json").read_bytes()
        pages = [[_candle(d, v) for d, v in sorted(adj.items())]]
        st, _ = self._refresh(_FakeToss(pages), syms=("X",))
        if st["full_toss"]:                                        # 다음 날 정상 증분(원시가, a=c)
            pr._merge_rows("X", [{"d": "2026-11-30", "o": next_close, "h": next_close,
                                  "l": next_close, "c": next_close, "v": 1, "a": next_close,
                                  "src": "toss"}])
        out = json.loads((self.cache / "X.json").read_text(encoding="utf-8"))["rows"]
        px = {c.dt.isoformat(): c.close
              for c in pr.histdata.rows_to_candles("X", out, adjusted=True)}
        return st, {"px": px, "unchanged": (self.cache / "X.json").read_bytes() == before}

    @staticmethod
    def _bdays() -> list[str]:
        from datetime import timedelta
        d, out = date(2026, 9, 1), []
        while d <= date(2026, 11, 27):
            if d.weekday() < 5:
                out.append(d.isoformat())
            d += timedelta(days=1)
        return out

    def test_audit_a_dividend_in_gap_no_seam_error(self) -> None:
        raw = {d: (100.0 if d < "2026-10-15" else 99.0) for d in self._bdays()}   # $1 배당락
        adj = {d: (v * 0.99 if d < "2026-10-15" else v) for d, v in raw.items()}
        st, r = self._audit_scenario(raw, adj, 99.0)
        self.assertEqual(st["full_toss"], 1)
        px = r["px"]
        self.assertAlmostEqual(px["2026-11-30"] / px["2026-11-27"] - 1, 0.0)    # 경계 수익률 0
        self.assertAlmostEqual(px["2026-11-30"] / px["2026-09-23"] - 1, 0.0)    # TR 0 (오차 0)

    def test_audit_b_split_in_gap_fails_closed(self) -> None:
        raw = {d: (100.0 if d < "2026-10-15" else 50.0) for d in self._bdays()}   # 2:1 분할
        adj = {d: (v / 2 if d < "2026-10-15" else v) for d, v in raw.items()}
        st, r = self._audit_scenario(raw, adj, 50.0)
        self.assertEqual((st["full_toss"], st["full_failed"], st["full_failed_syms"]),
                         (0, 1, ["X"]))
        self.assertTrue(st["full_failed_reasons"]["X"].startswith("split_suspect(k=2.0000"))
        self.assertTrue(r["unchanged"])                            # 쓰지 않음

    def test_audit_c_stopped_surfaces_stale_and_f13_warns(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts" / "harness"))
        import checks  # noqa: PLC0415  (scripts/harness/checks.py)
        self._cache("F", "2026-11-27")                             # 신선 → Nasdaq 429 로 중단
        # OLD(setUp, 09-22 정체) → 중단으로 미검사 꼬리(이전엔 gap_full_failed=0 으로 은폐)
        with mock.patch.object(pr, "_universe_refresh_pairs",
                               return_value=[("F", "stocks"), ("OLD", "stocks")]), \
                mock.patch.object(pr, "_hibeta_cached", return_value=[]), \
                mock.patch.object(pr, "_cached_universe", return_value=[]), \
                mock.patch.object(pr, "_live_client_cutoff", return_value=(None, self.CUTOFF)), \
                mock.patch.object(pr.histdata, "fetch_nasdaq_recent",
                                  side_effect=RuntimeError("HTTP 429")), \
                mock.patch.object(pr.time, "sleep"):
            pr.run_universe_refresh(mock.Mock(offline=False))
        s = json.loads(self.status.read_text(encoding="utf-8"))
        self.assertEqual((s["gap_full_failed"], s["stale_count"], s["stale_syms"]), (0, 1, ["OLD"]))
        self.assertTrue(s["stopped"].startswith("F:"))
        self.assertEqual(s["remaining"], 2)
        notice = pr._universe_refresh_notice()
        self.assertIn("stale=1", notice[0])
        self.assertIn("stopped=`F: RuntimeError: HTTP 429`", notice[0])
        board = pr.render_leaderboard([], bench={}, generated="g", start_default=date(2026, 9, 28),
                                      notices=notice)
        (self.tmp / "reports").mkdir()
        (self.tmp / "reports" / "paperlab_latest.md").write_text(board, encoding="utf-8")
        f = checks.check_f13_stale_books(checks.Context(root=self.tmp, scope=None))
        self.assertEqual([x.level for x in f if x.code == "F13"], ["warn"])
        self.assertIn("stopped=F: RuntimeError: HTTP 429", f[0].message)
        self.assertIn("stale=1", f[0].message)

    def _cache(self, sym: str, last: str) -> None:
        (self.cache / f"{sym}.json").write_text(json.dumps({"symbol": sym, "rows": _rows(last)}),
                                                encoding="utf-8")

    def test_toss_error_counts_failed_and_keeps_cache(self) -> None:
        st, _ = self._refresh(_FakeToss([], exc=TossAPIError(500, "internal", "x")))
        self.assertEqual((st["full_failed"], st["full_failed_syms"]), (1, ["OLD"]))
        self.assertEqual((self.cache / "OLD.json").read_bytes(), self.before)

    def test_toss_429_stops_toss_for_remaining_symbols(self) -> None:
        (self.cache / "OLD2.json").write_bytes(self.before)
        client = _FakeToss([], exc=RateLimitError(429, "too-many-requests", "x"))
        st, _ = self._refresh(client, syms=("OLD", "OLD2"))
        self.assertEqual(len(client.calls), 1)                     # 429 뒤 토스 추가 호출 없음
        self.assertEqual((st["full_failed"], st["full_failed_syms"]), (2, ["OLD", "OLD2"]))

    def test_no_client_counts_failed_as_before(self) -> None:
        st, _ = self._refresh(None)
        self.assertEqual((st["full_toss"], st["full_failed"], st["full_failed_syms"]),
                         (0, 1, ["OLD"]))
        self.assertEqual((self.cache / "OLD.json").read_bytes(), self.before)

    def test_failed_symbols_reach_leaderboard_notice(self) -> None:
        st_in = {"full": 2, "full_toss": 1, "full_failed": 2, "full_failed_syms": ["INTC", "FTNT"],
                 "full_failed_reasons": {"INTC": "no_overlap", "FTNT": "split_suspect(k=2.0000,ka=2.0)"},
                 "full_toss_detail": [{"sym": "AMD", "overlap": "2026-09-22", "k": 1.0101,
                                       "ka": 1.0, "rows": 47}],
                 "done": 1}                                        # pairs = 캐시의 OLD 1개

        def fake_refresh(pairs, *, stats, **kw):
            stats.update(st_in)
            return None
        with mock.patch.object(pr, "_polite_refresh", side_effect=fake_refresh), \
                mock.patch.object(pr, "_live_client_cutoff", return_value=(None, None)):
            pr.run_universe_refresh(mock.Mock(offline=False))
        s = json.loads(self.status.read_text(encoding="utf-8"))
        self.assertEqual(s["gap_full_toss_detail"], st_in["full_toss_detail"])
        self.assertEqual(s["gap_full_failed_reasons"], st_in["full_failed_reasons"])
        self.assertEqual((s["stopped"], s["remaining"]), (None, 0))
        notice = pr._universe_refresh_notice()
        self.assertEqual(len(notice), 1)
        self.assertIn("gap_full_failed=2", notice[0])
        self.assertIn("k=[1.0101,1.0101]", notice[0])
        self.assertIn("stopped=no", notice[0])
        self.assertIn("FAILED: INTC, FTNT", notice[0])
        self.assertNotIn("STALE STATUS", notice[0])
        board = pr.render_leaderboard([], bench={}, generated="g", start_default=date(2026, 9, 28),
                                      notices=notice)
        self.assertIn("FAILED: INTC, FTNT", board.splitlines()[3])  # Generated 줄 바로 아래

    def test_stale_status_marked(self) -> None:
        # 재실험 5: 직전 완료 세션(11-27 금) 마감 전에 만든 status → STALE STATUS.
        from datetime import datetime, timezone
        self.status.parent.mkdir(parents=True)
        self.status.write_text(json.dumps({"generated": "2026-11-26T22:00:00+00:00",
                                           "gap_full_failed": 0, "stale_count": 0}),
                               encoding="utf-8")
        now = datetime(2026, 11, 28, 2, 0, tzinfo=timezone.utc)   # 11-27 세션 마감 후
        self.assertIn("— **STALE STATUS**", pr._universe_refresh_notice(now)[0])
        self.status.write_text(json.dumps({"generated": "2026-11-27T22:30:00+00:00"}),
                               encoding="utf-8")                   # 11-27 마감 후 생성 → 신선
        self.assertNotIn("STALE STATUS", pr._universe_refresh_notice(now)[0])

    def test_notice_absent_without_status(self) -> None:
        self.assertEqual(pr._universe_refresh_notice(), [])


class SwingExcludeTest(_TmpCache):
    LEAK = ("BITX BOXX BSV CONL CURE DBB DRN FAS HIBL LABU MSTU PSQ SCZ SGOV SH SPXL SVIX "
            "TECL TECS TIP TNA UUP VIXM VIXY VWO").split()

    def test_r4_leak_list_excluded_from_swing_universe(self) -> None:
        self.assertEqual(len(self.LEAK), 25)
        self.assertTrue(set(self.LEAK) <= pr.SWING_EXCLUDE)
        self.touch("AAPL", "MSFT", "_meta", *self.LEAK)
        self.assertEqual(pr._cached_universe(), ["AAPL", "MSFT"])


if __name__ == "__main__":
    unittest.main()
