"""Audit: paper-lab identity checks (2026-12-01).

1) lrr_tqqq vs sma200_buffer_tqqq: replays both frozen rules on cached QQQ closes
   (data/_hist_cache/QQQ.json, close 'c') and prints QQQ/SMA200 ratio + each rule's state.
2) simple_rsi_uvxy vs tqqq_bh: replays Wilder RSI10(TQQQ) (same formula as research.rsi)
   and reports max RSI in the paper window vs threshold 79.
Read-only; does not touch src/ or ledgers.
Usage: python3 experiments/audit_lrr_sma200_identity.py [START]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = sys.argv[1] if len(sys.argv) > 1 else "2026-09-28"


def load(sym):
    rows = json.loads((ROOT / f"data/_hist_cache/{sym}.json").read_text())["rows"]
    return [r["d"] for r in rows], [r["c"] for r in rows]


def wilder_rsi(x, w):
    out = [None] * len(x)
    g = sum(max(x[t] - x[t - 1], 0) for t in range(1, w + 1)) / w
    l = sum(max(x[t - 1] - x[t], 0) for t in range(1, w + 1)) / w
    out[w] = 100 - 100 / (1 + g / l) if l > 0 else 100.0
    for t in range(w + 1, len(x)):
        ch = x[t] - x[t - 1]
        g = (g * (w - 1) + max(ch, 0)) / w
        l = (l * (w - 1) + max(-ch, 0)) / w
        out[t] = 100 - 100 / (1 + g / l) if l > 0 else 100.0
    return out


print("== (1) QQQ/SMA200 replay: lrr (band +-2%) vs buffer (+5/-3) vs lrs200 (no band)")
d, c = load("QQQ")
lrr, buf = "cash", False
for i in range(199, len(c)):
    m = sum(c[i - 199:i + 1]) / 200
    r = c[i] / m
    if r > 1.02:
        lrr = "tqqq"
    elif r < 0.98:
        lrr = "cash"
    if not buf and r > 1.05:
        buf = True
    elif buf and r < 0.97:
        buf = False
    if d[i] >= START:
        print(f"{d[i]} QQQ={c[i]:8.2f} SMA={m:8.2f} ratio={r:.4f} lrr={lrr:4s} "
              f"buf={'tqqq' if buf else 'cash'} lrs200={'tqqq' if r > 1 else 'cash'} "
              f"{'SAME' if (lrr == 'tqqq') == buf else 'DIFF'}")

print("\n== (2) RSI10(TQQQ) replay vs threshold 79 (full-history seed and 300-bar seed)")
d, c = load("TQQQ")
full = wilder_rsi(c, 10)
short = [None] * (len(c) - 300) + wilder_rsi(c[-300:], 10)
win = [i for i in range(len(c)) if d[i] >= START]
for i in win:
    print(f"{d[i]} TQQQ={c[i]:7.2f} RSI10={full[i]:6.2f} RSI10(300bar)={short[i]:6.2f} "
          f"{'UVXY' if full[i] > 79 else 'TQQQ'}")
print(f"max RSI10 in window = {max(full[i] for i in win):.2f}  (threshold 79)")
last_fire = [d[i] for i in range(len(c)) if full[i] is not None and full[i] > 79]
print(f"last date RSI10>79 in cache: {last_fire[-1] if last_fire else None}; "
      f"fires in last 252 bars: {sum(1 for i in range(len(c) - 252, len(c)) if full[i] > 79)}")
