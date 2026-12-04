"""R6-b 재시도 #1(12-05) 사전 소스 상태 탐침. 데이터는 저장하지 않는다(상태 코드만).

사용: .venv/bin/python experiments/2026-12-05_r6b_source_probe.py
Yahoo가 응답하면 사전등록 스크립트(experiments/2026-12-02_r6b_backfill_replay.py)를 그대로 실행한다.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from toss_trader import histdata as hd

SYMS = ["ABNB", "CRM"]


def probe(url: str, headers: dict | None = None) -> str:
    try:
        req = urllib.request.Request(url, headers=headers) if headers else url
        with hd._opener().open(req, timeout=20) as r:
            body = r.read(400)
            kind = "csv" if body[:5].lower().startswith(b"date") else ("json" if body[:1] in b"{[" else "other")
            return f"{r.status} {kind}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return f"ERR {type(e).__name__}: {e}"[:120]


def main() -> int:
    now = int(time.time())
    out = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "probe": {}}
    for s in SYMS:
        q = urllib.parse.quote(s)
        for host in hd._YAHOO_HOSTS:
            out["probe"][f"yahoo:{host}:{s}"] = probe(
                f"https://{host}/v8/finance/chart/{q}?period1={now - 40 * 86400}&period2={now}&interval=1d")
            time.sleep(1.6)
    out["probe"]["nasdaq:ABNB"] = probe(
        "https://api.nasdaq.com/api/quote/ABNB/historical?assetclass=stocks&fromdate=2026-09-01&limit=10",
        dict(hd._NASDAQ_HEADERS))
    out["probe"]["stooq:ABNB"] = probe("https://stooq.com/q/d/l/?s=abnb.us&i=d")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
