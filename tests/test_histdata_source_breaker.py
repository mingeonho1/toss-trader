"""차단(429/403)·연결 불가 소스를 한 실행 안에서 다시 시도하지 않는지."""
from __future__ import annotations

import urllib.error
from pathlib import Path

import pytest

from toss_trader import histdata


def _http(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("u", code, "x", {}, None)  # type: ignore[arg-type]


@pytest.fixture
def env(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(histdata, "CACHE_DIR", tmp_path)
    histdata.reset_blocked_sources()
    calls: list[str] = []
    yield monkeypatch, calls
    histdata.reset_blocked_sources()


def _rows():
    return [{"d": "2026-12-01", "o": 1, "h": 1, "l": 1, "c": 1, "a": 1, "v": 1}]


def test_blocked_sources_skipped_for_next_symbols(env):
    mp, calls = env

    def yahoo(sym):
        calls.append(f"yahoo:{sym}"); raise _http(429)

    def nasdaq(sym):
        calls.append(f"nasdaq:{sym}"); raise _http(403)

    def stooq(sym):
        calls.append(f"stooq:{sym}"); raise urllib.error.URLError("timed out")

    mp.setattr(histdata, "_fetch_yahoo_daily", yahoo)
    mp.setattr(histdata, "_fetch_nasdaq_daily", nasdaq)
    mp.setattr(histdata, "_fetch_stooq_daily", stooq)
    for sym in ("AAA", "BBB"):
        with pytest.raises(histdata.HistDataError):
            histdata.fetch_symbol(sym, force=True)
    assert calls == ["yahoo:AAA", "nasdaq:AAA", "stooq:AAA"]


def test_symbol_specific_error_does_not_block_source(env):
    mp, calls = env

    def yahoo(sym):
        calls.append(sym)
        if sym == "BAD":
            raise _http(404)
        return _rows()

    mp.setattr(histdata, "_fetch_yahoo_daily", yahoo)
    mp.setattr(histdata, "_fetch_nasdaq_daily", lambda s: _rows())
    histdata.fetch_symbol("BAD", force=True)   # 404 → nasdaq 로 성공
    out = histdata.fetch_symbol("GOOD", force=True)
    assert out["source"] == "yahoo" and calls == ["BAD", "GOOD"]


def test_wrapped_error_cause_detected():
    err = histdata.HistDataError("wrapped")
    err.__cause__ = _http(429)
    assert histdata._is_source_blocked_error(err)
    assert not histdata._is_source_blocked_error(ValueError("x"))
