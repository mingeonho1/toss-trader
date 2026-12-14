#!/usr/bin/env python3
"""시장 심판(expert market judge) — 게이트가 열린 날에만 Claude 전문가 심판을 돌린다.

파이프라인: ``daily_decision`` → ``llm_judge`` → **``market_judge``** (scoreboard 격리 단계).

1. 결정론 게이트(LLM 없음·저렴): 오늘 ET 세션에 트리거가 하나라도 있어야 돈다. 없으면
   ``data/loop/market_judge_runs.jsonl`` 에 "skip"(검사한 사유 포함)만 남기고 종료(알림 없음).
2. 게이트 통과 시 컨텍스트 번들(``data/loop/market_judge/<date>/bundle.md``)을 만들고 Claude Code
   를 헤드리스(읽기 전용 도구만, dontAsk 권한 모드)로 호출해 구조화 JSON 을 받는다.
3. 도메인 검증 → 실패 시 위반 사유를 붙여 1회 재프롬프트(최대 2회) → 그래도 실패면 "rejected".
4. 고정 템플릿 리포트 ``reports/judge/<date>.md`` → draft PR(병합 안 함) → Slack 봇 DM.

안전: 이 모듈은 어떤 주문 API 도 호출하지 않고, 실행/라이브 플래그를 넘기지 않으며, Claude 에게
쓰기/셸 도구를 주지 않는다(``--allowedTools`` 읽기·웹 전용 + ``--disallowedTools``). 하네스 F12 가
정적으로 검사한다.

``--agent market-judge`` 는 ``-p`` 와 함께 쓰면 ``--json-schema`` 구조화 출력이 사라진다(로컬 검증
2026-12-08: structured_output 누락). 그래서 에이전트 파일 본문을 ``--append-system-prompt-file`` 로
넘긴다(에이전트 정의는 ``.claude/agents/market-judge.md`` 단일 출처).

사용:
  PYTHONPATH=src python scripts/loop/market_judge.py --offline   # 게이트만(LLM/PR/Slack 없음)
  PYTHONPATH=src python scripts/loop/market_judge.py --dry-run   # LLM+리포트, PR/Slack 없음
  PYTHONPATH=src python scripts/loop/market_judge.py --force     # 게이트 무시
  입력 데이터 루트 오버라이드(읽기 전용): MARKET_JUDGE_INPUT_ROOT=/path/to/repo
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "src"
for _p in (str(SRC), str(ROOT / "scripts"), str(ROOT / "scripts" / "loop")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import llm_judge as lj  # noqa: E402  (JSONL IO·고우선 요청 판정 재사용)

# 입력(읽기 전용)은 오버라이드 가능, 출력은 항상 이 레포.
INPUT_ROOT = Path(os.environ.get("MARKET_JUDGE_INPUT_ROOT") or ROOT)
RUNS_FILE = ROOT / "data" / "loop" / "market_judge_runs.jsonl"
WORK_DIR = ROOT / "data" / "loop" / "market_judge"
REPORT_DIR = ROOT / "reports" / "judge"
AGENT_FILE = ROOT / ".claude" / "agents" / "market-judge.md"
PR_WORKTREE = ROOT / "data" / "_judge_pr"

# ── 게이트 임계값(문서화된 상수) ──────────────────────────────────────────────
Z_ABS_THRESHOLD = 2.0        # |z| 가 이 값을 '새로' 넘으면 트리거(전일 < 임계, 오늘 >= 임계).
Z_DELTA_THRESHOLD = 0.75     # 하루 |Δz| 가 이 값 이상이면 트리거.
DD_RATIO_THRESHOLD = 1.0     # dd_ratio(실측 낙폭/백테스트 MDD)가 새로 1.0 이상이면 트리거.
SHOCK_RETURN_THRESHOLD = 0.02  # QQQ/SPY 종가 대비 종가 |수익률| >= 2% 면 시장 충격 트리거.
SHOCK_SYMBOLS = ("QQQ", "SPY")
TRIGGER_CODES = ("STATE_TRANSITION", "HIGH_PRIORITY_REQUEST", "GPT_JUDGE_CHANGE",
                 "LIVE_REC_CHANGE", "Z_CROSS", "Z_JUMP", "DD_BREACH", "MARKET_SHOCK")
CUM_UNCHANGED_EPS = 1e-9     # 전일 대비 cum 변화가 이보다 작으면 "그날 손익 없음"(z 변화는 기계적).
COOLDOWN_DAYS = 7            # 같은 (코드+대상) 트리거가 최근 N일 내 심판 실행에 있었으면 억제.
COOLDOWN_EXEMPT = ("MARKET_SHOCK", "STATE_TRANSITION")
# 쿨다운 이력에서 "심판이 실제로 돈 날"로 세지 않는 상태(트리거가 있어도 심판 미실행).
_NOT_A_RUN = ("skip", "gate_only_offline")

# ── Claude 호출 ───────────────────────────────────────────────────────────────
MODEL = "claude-opus-5-5"
ALLOWED_TOOLS = "Read,Grep,Glob,WebSearch,WebFetch"
DISALLOWED_TOOLS = "Bash,Edit,Write,NotebookEdit"
MAX_TURNS = 40
MAX_BUDGET_USD = 3
MAX_ATTEMPTS = 2             # 최초 1 + 재프롬프트 1.
TOTAL_DEADLINE_S = 1140.0    # scoreboard 단계 타임아웃(1200s) 안에서 전 시도 합계.
BUNDLE_FILE_MAX_CHARS = 20000

PLAIN_SUMMARY_N = 3
PLAIN_SUMMARY_LABELS = ("오늘 무슨 일이 있었나", "걱정할 일인가", "내가 할 일")
STRENGTHS = ("strong", "moderate", "weak", "insufficient")
STRENGTH_BADGE = {"strong": "🟢강", "moderate": "🟡중", "weak": "🟠약", "insufficient": "⚪부족"}
ACTIONS = ("observe", "investigate", "user_decision")
ACTION_KO = {"observe": "관찰", "investigate": "조사", "user_decision": "사용자 결정"}
FOI_KO = {"fact": "사실", "inference": "추론", "mixed": "사실+추론"}
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# 포인트가 주문/실계좌 전환을 '권고'하는 표현(질문 user_question 은 검사 제외).
_ORDER_RE = re.compile(
    r"(매수|매도|주문)\s*(을|를)?\s*(하세요|하십시오|권고|추천|실행|내세요|넣으세요|하시길)"
    r"|실계좌\s*(로|으로)?\s*(의)?\s*전환\s*(하세요|권고|추천|을 권)"
    r"|라이브\s*(로)?\s*전환\s*(하세요|권고|추천)"
    r"|\b(place|submit)\s+(an?\s+)?(buy\s+|sell\s+)?orders?\b"
    r"|\bswitch\s+to\s+live\b|\bgo\s+live\b", re.I)


# ── 입력 로딩 ─────────────────────────────────────────────────────────────────
def load_closes(symbol: str, root: Path = INPUT_ROOT) -> list[tuple[str, float]]:
    """data/_hist_cache/<SYM>.json 의 (날짜, 종가) 오름차순. 없으면 []."""
    obj = lj._read_json(root / "data" / "_hist_cache" / f"{symbol}.json")
    out = []
    for r in obj.get("rows") or []:
        c = r.get("a", r.get("c"))
        if r.get("d") and isinstance(c, (int, float)):
            out.append((str(r["d"]), float(c)))
    return sorted(out)


def _by_session(rows: Sequence[Mapping[str, Any]]) -> dict[str, Mapping[str, Any]]:
    return {str(r.get("session_date")): r for r in rows if r.get("session_date")}


# ── 게이트(순수 함수) ─────────────────────────────────────────────────────────
def _trig(code: str, detail: str, **data: Any) -> dict[str, Any]:
    return {"code": code, "detail": detail, "data": data}


def _trigger_key(t: Mapping[str, Any]) -> tuple[str, str]:
    d = t.get("data") or {}
    return t["code"], str(d.get("strategy") or d.get("group") or d.get("symbol") or d.get("field") or "")


def _cum_unchanged(tm: Mapping[str, Any], pm: Mapping[str, Any]) -> bool:
    c, pc = tm.get("cum"), pm.get("cum")
    return (isinstance(c, (int, float)) and isinstance(pc, (int, float))
            and abs(c - pc) < CUM_UNCHANGED_EPS)


def _cooldown_keys(runs_rows: Sequence[Mapping[str, Any]], sd: str) -> set[tuple[str, str]]:
    """sd 직전 COOLDOWN_DAYS 일(오늘 제외) 안에 심판이 돈 날의 트리거 키."""
    try:
        today = date.fromisoformat(sd)
    except ValueError:
        return set()
    lo = today - timedelta(days=COOLDOWN_DAYS)
    keys: set[tuple[str, str]] = set()
    for r in runs_rows:
        try:
            d = date.fromisoformat(str(r.get("session_date")))
        except ValueError:
            continue
        if not lo <= d < today or r.get("status") in _NOT_A_RUN:
            continue
        keys |= {_trigger_key(t) for t in r.get("triggers") or [] if t.get("code")}
    return keys


def evaluate_gate(*, decisions_rows: Sequence[Mapping[str, Any]],
                  requests_rows: Sequence[Mapping[str, Any]],
                  judgments_rows: Sequence[Mapping[str, Any]],
                  closes: Mapping[str, Sequence[tuple[str, float]]],
                  runs_rows: Sequence[Mapping[str, Any]] | None = None,
                  suppressed: list[dict[str, Any]] | None = None
                  ) -> tuple[bool, list[dict[str, Any]]]:
    """오늘(decisions 마지막 행) vs 직전 세션. 반환 (run, triggers).

    기계적 노이즈 억제(억제된 항목은 ``suppressed`` 리스트에 사유와 함께 append → runs 로그에 기록):
    - LIVE_REC_CHANGE: 양쪽 중 하나라도 actionable 일 때만(관찰 선두끼리 교체는 무시).
    - Z_CROSS/Z_JUMP: 전일 대비 cum 불변(그날 손익 없음)이면 z 는 백테스트 기대치 누적으로만 움직인 것.
    - HIGH_PRIORITY_REQUEST(investigate_divergence): 그 전략의 z 트리거가 위 이유로 억제됐고 같은
      전략의 다른 트리거가 하나도 안 남았으면 함께 억제(같은 노이즈의 재탕).
    - 쿨다운: ``runs_rows`` 가 주어지면 최근 7일 내 심판 실행에 같은 (코드+전략/그룹/심볼)이 있던 트리거 억제.
      MARKET_SHOCK·STATE_TRANSITION 은 면제.
    """
    if not decisions_rows:
        return False, []
    today, prev = decisions_rows[-1], (decisions_rows[-2] if len(decisions_rows) > 1 else {})
    sd = str(today.get("session_date"))
    psd = str(prev.get("session_date")) if prev else None
    trig: list[dict[str, Any]] = []
    sup: list[dict[str, Any]] = suppressed if suppressed is not None else []
    mech_strats: set[str] = set()
    t_str = today.get("strategies") or {}
    p_str = prev.get("strategies") or {}

    # 1) 상태 전이
    for name in sorted(t_str):
        a, b = (p_str.get(name) or {}).get("state"), (t_str.get(name) or {}).get("state")
        if prev and a is not None and a != b:
            trig.append(_trig("STATE_TRANSITION", f"{name}: {a}→{b}", strategy=name, frm=a, to=b))

    # 2) 새 고우선 요청(직전 세션에 없던 type+strategy)
    prev_keys = {(r.get("type"), r.get("strategy"))
                 for r in lj.high_priority_requests(requests_rows, psd or "")}
    for r in lj.high_priority_requests(requests_rows, sd):
        if (r.get("type"), r.get("strategy")) not in prev_keys:
            trig.append(_trig("HIGH_PRIORITY_REQUEST",
                              f"{r.get('type')} {r.get('strategy') or '(전체)'} [{r.get('source', 'rule')}]",
                              type=r.get("type"), strategy=r.get("strategy"),
                              source=r.get("source", "rule")))

    # 3) GPT 판사: 강등 적용, 또는 stance/추천 변경(전일 대비, 둘 다 채택일 때)
    jby = _by_session(judgments_rows)
    jt, jp = jby.get(sd) or {}, (jby.get(psd) or {}) if psd else {}
    for d in jt.get("downgrades") or []:
        trig.append(_trig("GPT_JUDGE_CHANGE", f"강등 {d.get('strategy')}: {d.get('from')}→{d.get('to')}",
                          strategy=d.get("strategy"), frm=d.get("from"), to=d.get("to")))
    vt, vp = jt.get("validated") or {}, jp.get("validated") or {}
    if vt and vp:
        for k in ("stance", "recommended_strategy"):
            if vt.get(k) != vp.get(k):
                trig.append(_trig("GPT_JUDGE_CHANGE", f"{k}: {vp.get(k)}→{vt.get(k)}",
                                  field=k, frm=vp.get(k), to=vt.get(k)))

    # 4) 실계좌 추천 변경
    rt, rp = today.get("recommendation") or {}, prev.get("recommendation") or {}
    if prev:
        for g in sorted(set(rt) | set(rp)):
            a = {k: (rp.get(g) or {}).get(k) for k in ("name", "state", "actionable")}
            b = {k: (rt.get(g) or {}).get(k) for k in ("name", "state", "actionable")}
            if a != b and not (a["actionable"] is True or b["actionable"] is True):
                sup.append({"code": "LIVE_REC_CHANGE", "reason": "mechanical:non_actionable_swap",
                            "detail": f"{g}: {a['name']}({a['state']})→{b['name']}({b['state']})"})
            elif a != b:
                trig.append(_trig("LIVE_REC_CHANGE", f"{g}: {a['name']}({a['state']})→{b['name']}({b['state']})",
                                  group=g, frm=a, to=b))

    # 5) z 교차 / 급변 / dd_ratio 돌파
    for name in sorted(t_str):
        tm, pm = t_str.get(name) or {}, p_str.get(name) or {}
        z, pz = tm.get("z"), pm.get("z")
        if isinstance(z, (int, float)) and isinstance(pz, (int, float)):
            z_trigs = []
            if abs(z) >= Z_ABS_THRESHOLD > abs(pz):
                z_trigs.append(_trig("Z_CROSS", f"{name}: z {pz:+.2f}→{z:+.2f} (|z|≥{Z_ABS_THRESHOLD})",
                                     strategy=name, z_prev=pz, z=z))
            if abs(z - pz) >= Z_DELTA_THRESHOLD:
                z_trigs.append(_trig("Z_JUMP", f"{name}: Δz {z - pz:+.2f}", strategy=name, z_prev=pz, z=z))
            if z_trigs and _cum_unchanged(tm, pm):
                mech_strats.add(name)
                sup += [{"code": zt["code"], "detail": zt["detail"],
                         "reason": "mechanical:cum_unchanged"} for zt in z_trigs]
            else:
                trig += z_trigs
        dr, pdr = tm.get("dd_ratio"), pm.get("dd_ratio")
        if isinstance(dr, (int, float)) and isinstance(pdr, (int, float)) \
                and dr >= DD_RATIO_THRESHOLD > pdr:
            trig.append(_trig("DD_BREACH", f"{name}: dd_ratio {pdr:.2f}→{dr:.2f}",
                              strategy=name, dd_prev=pdr, dd=dr))

    # 6) 시장 충격(세션 날짜 이하 마지막 두 종가)
    for sym in SHOCK_SYMBOLS:
        cl = [c for c in closes.get(sym) or [] if c[0] <= sd]
        if len(cl) >= 2 and cl[-2][1] > 0:
            ret = cl[-1][1] / cl[-2][1] - 1.0
            if abs(ret) >= SHOCK_RETURN_THRESHOLD:
                trig.append(_trig("MARKET_SHOCK", f"{sym} {cl[-1][0]} 종가 {ret * 100:+.2f}%",
                                  symbol=sym, date=cl[-1][0], ret=round(ret, 6)))

    # 7) 같은 노이즈의 재탕 고우선 요청 제거
    kept: list[dict[str, Any]] = []
    for t in trig:
        d = t["data"]
        if t["code"] == "HIGH_PRIORITY_REQUEST" and d.get("type") == "investigate_divergence" \
                and d.get("strategy") in mech_strats \
                and not any(o["code"] != "HIGH_PRIORITY_REQUEST"
                            and (o["data"].get("strategy") == d.get("strategy")) for o in trig):
            sup.append({"code": t["code"], "detail": t["detail"],
                        "reason": "mechanical:divergence_from_suppressed_z"})
        else:
            kept.append(t)
    trig = kept

    # 8) 쿨다운
    if runs_rows is not None:
        seen = _cooldown_keys(runs_rows, sd)
        kept = []
        for t in trig:
            if t["code"] not in COOLDOWN_EXEMPT and _trigger_key(t) in seen:
                sup.append({"code": t["code"], "detail": t["detail"],
                            "reason": f"cooldown:{COOLDOWN_DAYS}d"})
            else:
                kept.append(t)
        trig = kept
    return bool(trig), trig


# ── 번들 ──────────────────────────────────────────────────────────────────────
BUNDLE_REPORTS = ("reports/decision_latest.md", "reports/scoreboard_latest.md",
                  "reports/paperlab_latest.md", "reports/forward_paper_latest.md",
                  "reports/forward_lifecycle_latest.md")


def build_bundle(*, session_date: str, triggers: Sequence[Mapping[str, Any]],
                 decisions_rows: Sequence[Mapping[str, Any]],
                 requests_rows: Sequence[Mapping[str, Any]],
                 judgments_rows: Sequence[Mapping[str, Any]],
                 closes: Mapping[str, Sequence[tuple[str, float]]],
                 root: Path = INPUT_ROOT, forced: bool = False) -> tuple[str, list[str]]:
    """(bundle markdown, sources). sources = internal_evidence 가 참조할 수 있는 상대경로."""
    sessions = [str(r.get("session_date")) for r in decisions_rows[-2:]]
    sections: list[tuple[str, str]] = []
    sections.append(("data/loop/decisions.jsonl", "\n".join(
        json.dumps(r, ensure_ascii=False) for r in decisions_rows[-2:])))
    sections.append(("data/loop/requests.jsonl", "\n".join(
        json.dumps(r, ensure_ascii=False) for r in requests_rows
        if str(r.get("session_date")) in sessions)))
    jrows = [{k: r.get(k) for k in ("session_date", "llm_status", "validated", "downgrades")}
             for r in judgments_rows if str(r.get("session_date")) in sessions]
    sections.append(("data/loop/llm_judgments.jsonl", "\n".join(
        json.dumps(r, ensure_ascii=False) for r in jrows)))
    for sym in SHOCK_SYMBOLS:
        cl = [c for c in closes.get(sym) or [] if c[0] <= session_date][-10:]
        if cl:
            sections.append((f"data/_hist_cache/{sym}.json",
                             "\n".join(f"{d} close={c}" for d, c in cl)))
    for rel in BUNDLE_REPORTS:
        p = root / rel
        if p.exists():
            try:
                text = p.read_text(encoding="utf-8")
            except OSError:
                continue
            if len(text) > BUNDLE_FILE_MAX_CHARS:
                text = text[:BUNDLE_FILE_MAX_CHARS] + "\n…(잘림)"
            sections.append((rel, text))
    sources = [rel for rel, _ in sections]
    L = [f"# 시장 심판 번들 — ET 세션 {session_date}", "",
         "## GATE TRIGGERS", "| code | detail | data |", "|---|---|---|"]
    for t in triggers:
        L.append(f"| {t['code']} | {t['detail']} | `{json.dumps(t.get('data', {}), ensure_ascii=False)}` |")
    if forced and not triggers:
        L.append("| FORCED | 게이트 조건 없음 — 사용자가 --force 로 수동 실행(테스트). 트리거 부재는 이상이 아님 | `{}` |")
    L += ["", "## SOURCES (internal_evidence.source_file 허용값)"] + [f"- {s}" for s in sources] + [""]
    for rel, text in sections:
        L += [f"### source: {rel}", "````", text.rstrip(), "````", ""]
    return "\n".join(L), sources


# ── 스키마 ────────────────────────────────────────────────────────────────────
def output_schema() -> dict[str, Any]:
    def obj(props: dict[str, Any]) -> dict[str, Any]:
        return {"type": "object", "additionalProperties": False,
                "properties": props, "required": list(props)}
    s = {"type": "string"}
    internal = obj({"metric": s, "value": s, "source_file": s})
    external = obj({"claim": s, "url": s, "publisher": s, "published_date": s, "accessed_date": s})
    point = obj({
        "title": s, "plain_explanation": s, "why_it_matters": s,
        "internal_evidence": {"type": "array", "items": internal, "minItems": 1},
        "external_evidence": {"type": "array", "items": external},
        "evidence_strength": {"type": "string", "enum": list(STRENGTHS)},
        "counter_evidence": s,
        "fact_or_inference": {"type": "string", "enum": list(FOI_KO)},
        "suggested_action": {"type": "string", "enum": list(ACTIONS)},
        "user_question": {"type": ["string", "null"]},
    })
    return obj({
        "verdict_line": {"type": "string", "maxLength": 80},
        "plain_summary": {"type": "array", "items": s, "minItems": PLAIN_SUMMARY_N,
                          "maxItems": PLAIN_SUMMARY_N},
        "run_reason": s,
        "points": {"type": "array", "items": point, "minItems": 1, "maxItems": 5},
        "market_context": s,
        "quant_perspective": {"type": "array", "items": obj({"idea": s, "reference": s, "url": s})},
        "not_judged": {"type": "array", "items": s},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
    })


# ── 도메인 검증 ───────────────────────────────────────────────────────────────
def _is_http(u: Any) -> bool:
    if not isinstance(u, str):
        return False
    p = urlparse(u.strip())
    return p.scheme in ("http", "https") and bool(p.netloc)


def validate(obj: Mapping[str, Any], sources: Sequence[str]) -> list[str]:
    """도메인 위반 목록(비면 통과)."""
    errs: list[str] = []
    for k in output_schema()["required"]:
        if k not in obj:
            errs.append(f"필수 키 누락: {k}")
    if errs:
        return errs
    vl = obj.get("verdict_line")
    if not isinstance(vl, str) or not vl.strip() or len(vl) > 80:
        errs.append("verdict_line 은 1~80자 한 줄이어야 함")
    conf = obj.get("confidence")
    if not isinstance(conf, (int, float)) or isinstance(conf, bool) or not 0 <= conf <= 1:
        errs.append(f"confidence 범위 밖: {conf!r}")
    ps = obj.get("plain_summary")
    if not isinstance(ps, list) or len(ps) != PLAIN_SUMMARY_N \
            or not all(isinstance(x, str) and x.strip() for x in ps):
        errs.append(f"plain_summary 는 비어 있지 않은 문자열 정확히 {PLAIN_SUMMARY_N}개여야 함"
                    f"({' / '.join(PLAIN_SUMMARY_LABELS)})")
    pts = obj.get("points")
    if not isinstance(pts, list) or not 1 <= len(pts) <= 5:
        return errs + ["points 는 1~5개여야 함"]
    src = set(sources)
    for i, p in enumerate(pts, 1):
        tag = f"포인트 {i}"
        pe = p.get("plain_explanation")
        if not isinstance(pe, str) or not pe.strip():
            errs.append(f"{tag}: plain_explanation(쉬운 말 2~3문장)이 비어 있음")
        ints = p.get("internal_evidence") or []
        if not ints:
            errs.append(f"{tag}: internal_evidence 가 1개 이상 필요")
        for ev in ints:
            if ev.get("source_file") not in src:
                errs.append(f"{tag}: internal_evidence.source_file 이 번들 SOURCES 에 없음: "
                            f"{ev.get('source_file')!r}")
        domains = set()
        for ev in p.get("external_evidence") or []:
            if not _is_http(ev.get("url")):
                errs.append(f"{tag}: external_evidence url 이 http(s) 가 아님: {ev.get('url')!r}")
            else:
                domains.add(urlparse(ev["url"].strip()).netloc.lower().removeprefix("www."))
            if not _DATE_RE.match(str(ev.get("published_date") or "")):
                errs.append(f"{tag}: external_evidence published_date 누락/형식 오류(YYYY-MM-DD): "
                            f"{ev.get('published_date')!r}")
        if p.get("evidence_strength") == "strong":
            n_src = len(domains) + (1 if ints else 0)   # 내부 데이터 전체를 1개 출처로 센다.
            if n_src < 2 or not domains:
                errs.append(f"{tag}: strong 은 독립 출처 2개 이상(외부 도메인 ≥1 포함) 필요 — 현재 {n_src}")
        text = " ".join(str(p.get(k) or "") for k in ("title", "plain_explanation", "why_it_matters", "counter_evidence"))
        if _ORDER_RE.search(text):
            errs.append(f"{tag}: 주문·실계좌 전환을 권고하는 표현 금지")
        if p.get("suggested_action") == "user_decision" and not (p.get("user_question") or "").strip():
            errs.append(f"{tag}: user_decision 에는 구체적 user_question 이 필요")
    for q in obj.get("quant_perspective") or []:
        if not _is_http(q.get("url")):
            errs.append(f"quant_perspective url 이 http(s) 가 아님: {q.get('url')!r}")
    return errs


# ── Claude 러너(읽기 전용 도구만) ─────────────────────────────────────────────
def agent_body(path: Path = AGENT_FILE) -> str:
    text = path.read_text(encoding="utf-8")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    return text.lstrip()


def claude_bin() -> str | None:
    return os.environ.get("CLAUDE_BIN") or shutil.which("claude")


def build_claude_argv(binary: str, prompt: str, schema: Mapping[str, Any],
                      system_prompt_file: Path) -> list[str]:
    return [binary, "-p", prompt,
            "--append-system-prompt-file", str(system_prompt_file),
            "--output-format", "json",
            "--json-schema", json.dumps(schema, ensure_ascii=False),
            "--model", MODEL,
            "--permission-mode", "dontAsk",
            "--allowedTools", ALLOWED_TOOLS,
            "--disallowedTools", DISALLOWED_TOOLS,
            "--max-turns", str(MAX_TURNS),
            "--max-budget-usd", str(MAX_BUDGET_USD),
            "--no-session-persistence",
            "--strict-mcp-config"]


def parse_claude_stdout(stdout: str) -> dict[str, Any]:
    try:
        d = json.loads(stdout)
    except (ValueError, TypeError) as e:
        return {"status": "error", "error": f"stdout JSON 파싱 실패: {e}"}
    if not isinstance(d, dict):
        return {"status": "error", "error": "stdout 최상위가 객체가 아님"}
    meta = {"cost_usd": d.get("total_cost_usd"), "num_turns": d.get("num_turns")}
    if d.get("is_error"):
        return {"status": "error", "error": f"claude is_error: {str(d.get('result'))[:200]}", **meta}
    so = d.get("structured_output")
    if not isinstance(so, dict):
        return {"status": "error", "error": "structured_output 없음", **meta}
    return {"status": "ok", "output": so, **meta}


def default_claude_runner(prompt: str, schema: Mapping[str, Any], *,
                          system_prompt_file: Path, timeout: float) -> dict[str, Any]:
    binary = claude_bin()
    if not binary:
        return {"status": "error", "error": "claude 바이너리 없음(CLAUDE_BIN/PATH)"}
    argv = build_claude_argv(binary, prompt, schema, system_prompt_file)
    env = dict(os.environ)
    # 구독(OAuth) 로그인만 쓴다 — API 키가 환경에 있어도 넘기지 않아 API 과금 경로를 막는다.
    for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        env.pop(k, None)
    if os.name != "nt":
        env["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + env.get("PATH", "/usr/bin:/bin")
    try:
        proc = subprocess.run(argv, cwd=str(ROOT), capture_output=True, text=True,
                              timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return {"status": "error", "error": f"타임아웃 {timeout:.0f}s 초과"}
    except (OSError, subprocess.SubprocessError) as e:
        return {"status": "error", "error": f"{type(e).__name__}: {e}"}
    if proc.returncode != 0 and not proc.stdout.strip():
        return {"status": "error", "error": f"rc={proc.returncode}: {(proc.stderr or '').strip()[-200:]}"}
    return parse_claude_stdout(proc.stdout)


def build_task_prompt(bundle_path: Path, session_date: str,
                      prior_errors: Sequence[str] | None = None) -> str:
    L = [f"ET 세션 {session_date} 시장 심판을 수행하세요.",
         f"번들: {bundle_path} — 먼저 Read 로 전부 읽으세요.",
         "시스템 프롬프트의 method·evidence_rules·prohibitions 를 따르고, "
         "JSON 스키마에 맞는 구조화 출력만 내세요."]
    if prior_errors:
        L.append("이전 응답이 다음 검증 규칙을 위반했습니다. 이것만 고치세요:")
        L += [f"- {e}" for e in prior_errors]
    return "\n".join(L)


# ── 리포트(고정 템플릿) ───────────────────────────────────────────────────────
SUMMARY_HEADING = "## 한눈에 보기"
GLOSSARY_HEADING = "## 용어 풀이"
REPORT_SECTIONS = ("## 1. 오늘 심판을 돌린 이유", "## 2. 볼 포인트", "## 3. 시장·뉴스 맥락",
                   "## 4. 퀀트 관점 (참고 자료)", "## 5. 판단하지 않은 것·불확실성", "## 6. 출처 목록")


_LONG_FLOAT_RE = re.compile(r"\d+\.\d{5,}")


def round_floats(text: Any) -> str:
    """문자열 안의 긴 소수(소수점 5자리 이상)를 반올림: |값|>=1 이면 2자리, 아니면 4자리."""
    def _r(m: re.Match[str]) -> str:
        v = float(m.group(0))
        return f"{v:.2f}" if abs(v) >= 1 else f"{v:.4f}"
    return _LONG_FLOAT_RE.sub(_r, str(text if text is not None else ""))


def _cell(x: Any) -> str:
    return round_floats(x).replace("|", "\\|").replace("\n", " ")


def _fmt_val(v: Any) -> str:
    if isinstance(v, Mapping):     # LIVE_REC_CHANGE 의 frm/to: {"name","state","actionable"}
        return f"{v.get('name')}({v.get('state')})"
    if isinstance(v, float):
        return f"{v:.2f}" if abs(v) >= 1 else f"{v:.4f}"
    return str(v)


def _trigger_value(t: Mapping[str, Any]) -> str:
    d = t.get("data") or {}
    keys = [k for k in ("z_prev", "z", "dd_prev", "dd", "ret", "frm", "to") if k in d]
    return ", ".join(f"{k}={_fmt_val(d[k])}" for k in keys) or "-"


# ── 용어 풀이(결정론 사전 — 렌더된 본문에 나온 용어만 출력) ────────────────────
_ASCII_WORD = r"(?<![A-Za-z0-9_]){}(?![A-Za-z0-9_])"
GLOSSARY: tuple[tuple[str, str, str], ...] = (
    # (표시 용어, 본문 검색 정규식, 설명)
    ("z", _ASCII_WORD.format("z"),
     "백테스트가 기대한 성과와 실제 성과가 얼마나 벗어났는지 나타내는 점수예요. ±2를 넘으면 드문 일이에요."),
    ("MDD", _ASCII_WORD.format("MDD"), "최고점 대비 가장 크게 떨어진 폭(최대 낙폭)이에요."),
    ("dd_ratio / DD비율", r"dd_ratio|DD\s*비율",
     "지금 낙폭 ÷ 백테스트 최대 낙폭이에요. 1을 넘으면 백테스트에서 본 최악보다 더 많이 빠졌다는 뜻이에요."),
    ("cum", _ASCII_WORD.format("cum"), "누적수익이에요."),
    ("WARMUP", _ASCII_WORD.format("WARMUP"),
     "거래일이 21일 미만이라 아직 판단하지 않는 준비 단계예요."),
    ("EVALUATING", _ASCII_WORD.format("EVALUATING"),
     "거래일 21~62일째로, 지켜보며 평가하는 중인 단계예요. 아직 추천 대상이 아니에요."),
    ("CANDIDATE", _ASCII_WORD.format("CANDIDATE"),
     "63일 이상 지났고 성과·낙폭 조건을 5일 연속 만족해 후보로 올라선 단계예요."),
    ("LIVE_READY", _ASCII_WORD.format("LIVE_READY"),
     "후보 상태를 21일 넘게 유지한 1위 전략이에요. 실계좌 전환은 직접 승인해야만 가능해요."),
    ("DEMOTED", _ASCII_WORD.format("DEMOTED"),
     "낙폭이 너무 크거나 z가 −2 아래로 떨어져 강등된 상태예요."),
    ("RETIRED", _ASCII_WORD.format("RETIRED"),
     "강등된 채 21일 연속 회복하지 못해 퇴출된 상태예요."),
    ("actionable", _ASCII_WORD.format("actionable"),
     "실계좌에서 쓸 수 있는 추천인지 여부예요. CANDIDATE 이상일 때만 true가 돼요."),
    ("관찰 선두", r"관찰\s*선두", "그룹 안에서 지금 성과가 제일 좋지만 아직 추천은 아닌 전략이에요."),
    ("페이퍼", r"페이퍼", "실제 돈 없이 가상으로만 매매해 보는 모의 운용이에요."),
    ("게이트", r"게이트", "오늘 평소와 다른 일이 있는지 기계적으로 걸러내는 검사예요. 통과해야 이 리포트가 만들어져요."),
    ("Z_CROSS", _ASCII_WORD.format("Z_CROSS"), "z가 ±2를 새로 넘었다는 신호예요."),
    ("Z_JUMP", _ASCII_WORD.format("Z_JUMP"), "z가 하루 만에 크게(0.75 이상) 움직였다는 신호예요."),
    ("DD_BREACH", _ASCII_WORD.format("DD_BREACH"), "dd_ratio가 새로 1을 넘었다는 신호예요."),
    ("STATE_TRANSITION", _ASCII_WORD.format("STATE_TRANSITION"), "전략의 단계가 바뀌었다는 신호예요."),
    ("HIGH_PRIORITY_REQUEST", _ASCII_WORD.format("HIGH_PRIORITY_REQUEST"),
     "시스템이 우선 점검이 필요하다고 올린 요청이 새로 생겼다는 신호예요."),
    ("GPT_JUDGE_CHANGE", _ASCII_WORD.format("GPT_JUDGE_CHANGE"), "GPT 판사의 의견이 바뀌었거나 강등을 적용했다는 신호예요."),
    ("LIVE_REC_CHANGE", _ASCII_WORD.format("LIVE_REC_CHANGE"), "실계좌 추천 쪽이 바뀌었다는 신호예요."),
    ("MARKET_SHOCK", _ASCII_WORD.format("MARKET_SHOCK"), "QQQ나 SPY가 하루에 2% 넘게 움직였다는 신호예요."),
)


def render_glossary(text: str) -> list[str]:
    """``text`` 에 실제로 나온 용어만 골라 '## 용어 풀이' 섹션 줄 목록(없으면 [])."""
    rows = [f"- **{term}** — {desc}" for term, pat, desc in GLOSSARY if re.search(pat, text)]
    return [GLOSSARY_HEADING, "", *rows, ""] if rows else []


def render_report(rec: Mapping[str, Any]) -> str:
    sd, out = rec["session_date"], rec.get("output") or {}
    status = rec.get("status")
    L = [f"# 시장 심판 리포트 — {sd} (ET 세션)", ""]
    if status == "accepted":
        L.append(f"> {out.get('verdict_line', '')}")
    else:
        L.append(f"> ⚠️ 심판 응답이 검증을 통과하지 못했습니다(status={status}). 아래는 게이트 정보와 위반 내역입니다.")
    if status == "accepted" and out.get("plain_summary"):
        L += ["", SUMMARY_HEADING, ""]
        L += [f"- **{lab}** — {_cell(x)}" for lab, x in zip(PLAIN_SUMMARY_LABELS, out["plain_summary"])]
    L += ["", REPORT_SECTIONS[0], ""]
    if out.get("run_reason") and status == "accepted":
        L += [round_floats(out["run_reason"]), ""]
    L += ["| 코드 | 내용 | 수치 |", "|---|---|---|"]
    L += [f"| {t['code']} | {_cell(t['detail'])} | {_cell(_trigger_value(t))} |"
          for t in rec.get("triggers") or []]
    if rec.get("forced") and not rec.get("triggers"):
        L.append("| FORCED | 게이트 조건 없음 — 수동 실행(--force) | - |")
    L += ["", REPORT_SECTIONS[1], ""]
    if status != "accepted":
        L.append("- 검증 위반:")
        L += [f"  - {e}" for e in rec.get("validation_errors") or []] or ["  - (없음)"]
        L.append("")
    sources: list[str] = []
    for i, p in enumerate(out.get("points") or [] if status == "accepted" else [], 1):
        L += [f"### {i}. {round_floats(p.get('title', ''))}", ""]
        if p.get("plain_explanation"):
            L += [f"**쉽게 말하면** — {round_floats(p['plain_explanation'])}", ""]
        L += [f"**왜 중요한가** — {round_floats(p.get('why_it_matters', ''))}", "",
              "**근거(내부 데이터)**", "", "| 지표 | 값 | 파일 |", "|---|---|---|"]
        for ev in p.get("internal_evidence") or []:
            L.append(f"| {_cell(ev.get('metric'))} | {_cell(ev.get('value'))} | `{_cell(ev.get('source_file'))}` |")
            sources.append(f"`{ev.get('source_file')}` (내부)")
        L += ["", "**외부 근거**", ""]
        ext = p.get("external_evidence") or []
        if ext:
            L += ["| 주장 | 출처 | 날짜 | 링크 |", "|---|---|---|---|"]
            for ev in ext:
                L.append(f"| {_cell(ev.get('claim'))} | {_cell(ev.get('publisher'))} | "
                         f"{_cell(ev.get('published_date'))} | [링크]({ev.get('url')}) |")
                sources.append(f"{ev.get('publisher')} — {ev.get('url')} ({ev.get('published_date')})")
        else:
            L.append("- 없음")
        L += ["", f"**근거 강도** {STRENGTH_BADGE.get(p.get('evidence_strength'), '?')} · "
              f"{FOI_KO.get(p.get('fact_or_inference'), p.get('fact_or_inference'))}", "",
              f"**반대 근거** — {round_floats(p.get('counter_evidence', ''))}", "",
              f"**제안: {ACTION_KO.get(p.get('suggested_action'), p.get('suggested_action'))}**"
              + (f" — 질문: {p['user_question']}" if p.get("user_question") else ""), ""]
    L += [REPORT_SECTIONS[2], "",
          round_floats((out.get("market_context") if status == "accepted" else None) or "- 없음"), ""]
    L += [REPORT_SECTIONS[3], ""]
    qp = out.get("quant_perspective") or [] if status == "accepted" else []
    L += [f"- {q.get('idea')} — {q.get('reference')} ([링크]({q.get('url')}))" for q in qp] or ["- 없음"]
    sources += [f"{q.get('reference')} — {q.get('url')}" for q in qp]
    L += ["", REPORT_SECTIONS[4], ""]
    nj = out.get("not_judged") or [] if status == "accepted" else []
    L += [f"- {x}" for x in nj] or ["- 없음"]
    L += ["", REPORT_SECTIONS[5], ""]
    L += [f"- {s}" for s in dict.fromkeys(sources)] or ["- 없음"]
    L += [""] + render_glossary("\n".join(L))
    conf = out.get("confidence") if status == "accepted" else None
    L += ["", "---", f"model `{rec.get('model')}` · attempts {len(rec.get('attempts') or [])} · "
          f"status **{status}** · confidence {conf if conf is not None else '-'} · "
          f"prompt_hash `{rec.get('prompt_hash')}`", ""]
    return "\n".join(L)


# ── PR(draft; 병합 안 함) ─────────────────────────────────────────────────────
GIT_AUTHOR = ("mingeonho1", "102270909+mingeonho1@users.noreply.github.com")


def _sh(argv: Sequence[str], cwd: Path, timeout: float = 120.0) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    # 구독(OAuth) 로그인만 쓴다 — API 키가 환경에 있어도 넘기지 않아 API 과금 경로를 막는다.
    for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        env.pop(k, None)
    if os.name != "nt":
        env["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + env.get("PATH", "/usr/bin:/bin")
    return subprocess.run(list(argv), cwd=str(cwd), capture_output=True, text=True,
                          timeout=timeout, env=env)


def default_pr_creator(session_date: str, report_path: Path, title: str, body: str) -> dict[str, Any]:
    branch = f"judge/{session_date}"
    rel = f"reports/judge/{session_date}.md"
    wt = PR_WORKTREE
    try:
        _sh(["git", "fetch", "origin", "main"], ROOT)
        _sh(["git", "worktree", "remove", "--force", str(wt)], ROOT)
        r = _sh(["git", "worktree", "add", "-B", branch, str(wt), "origin/main"], ROOT)
        if r.returncode != 0:
            return {"status": "error", "detail": f"worktree: {r.stderr.strip()[-200:]}"}
        (wt / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(report_path, wt / rel)
        _sh(["git", "add", rel], wt)
        r = _sh(["git", "-c", f"user.name={GIT_AUTHOR[0]}", "-c", f"user.email={GIT_AUTHOR[1]}",
                 "commit", "-m", f"judge: 시장 심판 리포트 {session_date}"], wt)
        if r.returncode != 0:
            return {"status": "error", "detail": f"commit: {(r.stdout + r.stderr).strip()[-200:]}"}
        r = _sh(["git", "push", "-f", "-u", "origin", branch], wt)
        if r.returncode != 0:
            return {"status": "error", "detail": f"push: {r.stderr.strip()[-200:]}"}
        r = _sh(["gh", "pr", "create", "--draft", "--base", "main", "--head", branch,
                 "--title", title, "--body", body], wt)
        if r.returncode != 0:
            v = _sh(["gh", "pr", "view", branch, "--json", "url", "-q", ".url"], wt)
            if v.returncode == 0 and v.stdout.strip():
                # 이미 있는 PR — 재생성된 리포트가 반영되도록 제목·본문을 갱신한다.
                e = _sh(["gh", "pr", "edit", branch, "--title", title, "--body", body], wt)
                if e.returncode != 0:
                    return {"status": "exists", "url": v.stdout.strip(),
                            "detail": f"edit: {e.stderr.strip()[-200:]}"}
                return {"status": "updated", "url": v.stdout.strip()}
            return {"status": "error", "detail": f"gh: {r.stderr.strip()[-200:]}"}
        return {"status": "created", "url": r.stdout.strip().splitlines()[-1]}
    except (OSError, subprocess.SubprocessError) as e:
        return {"status": "error", "detail": f"{type(e).__name__}: {e}"}
    finally:
        try:
            _sh(["git", "worktree", "remove", "--force", str(wt)], ROOT)
        except (OSError, subprocess.SubprocessError):
            pass


_PR_NUM_RE = re.compile(r"/pull/(\d+)\s*$")


def default_pr_closer(new_pr_url: str | None, *,
                      sh: Callable[..., subprocess.CompletedProcess] = _sh) -> dict[str, Any]:
    """새 draft PR 이 생긴 뒤 이전 judge/* OPEN PR 을 닫고(코멘트 + 브랜치 삭제) 닫은 번호를 돌려준다.

    개별 실패는 errors 에만 남기고 계속한다(호출 측도 예외를 삼킨다 — 실행 실패로 번지지 않음).
    """
    m = _PR_NUM_RE.search(new_pr_url or "")
    if not m:
        return {"closed": [], "errors": [f"새 PR 번호 파싱 실패: {new_pr_url!r}"]}
    new_n = int(m.group(1))
    r = sh(["gh", "pr", "list", "--state", "open", "--limit", "100",
            "--json", "number,headRefName"], ROOT)
    if r.returncode != 0:
        return {"closed": [], "errors": [f"gh pr list: {(r.stderr or '').strip()[-200:]}"]}
    try:
        prs = json.loads(r.stdout or "[]")
    except ValueError as e:
        return {"closed": [], "errors": [f"gh pr list JSON: {e}"]}
    closed: list[int] = []
    errors: list[str] = []
    for pr in prs:
        n = pr.get("number")
        if not isinstance(n, int) or n == new_n or not str(pr.get("headRefName", "")).startswith("judge/"):
            continue
        c = sh(["gh", "pr", "close", str(n), "--delete-branch",
                "--comment", f"새 리포트 #{new_n}로 대체되어 닫습니다"], ROOT)
        if c.returncode == 0:
            closed.append(n)
        else:
            errors.append(f"#{n}: {(c.stderr or '').strip()[-200:]}")
    return {"closed": closed, "errors": errors}


def pr_title(rec: Mapping[str, Any]) -> str:
    vl = (rec.get("output") or {}).get("verdict_line") if rec.get("status") == "accepted" else "기각(검증 실패)"
    return f"심판 리포트 {rec['session_date']}: {vl}"


def pr_body(rec: Mapping[str, Any]) -> str:
    L = [f"ET 세션 {rec['session_date']} 시장 심판 리포트(자동 생성 · draft · 병합하지 않음).", "",
         f"- status: {rec.get('status')} · triggers: {', '.join(sorted({t['code'] for t in rec.get('triggers') or []}))}"]
    if rec.get("status") == "accepted":
        for i, p in enumerate((rec.get("output") or {}).get("points") or [], 1):
            L.append(f"- {i}. {p.get('title')} · {STRENGTH_BADGE.get(p.get('evidence_strength'))} · "
                     f"{ACTION_KO.get(p.get('suggested_action'))}")
    L += ["", "🤖 Generated with [Claude Code](https://claude.com/claude-code)"]
    return "\n".join(L)


# ── Slack 봇 DM ───────────────────────────────────────────────────────────────
SLACK_URL = "https://slack.com/api/chat.postMessage"


def slack_config() -> tuple[str, str] | None:
    try:
        from toss_trader.config import load_dotenv
        load_dotenv(ROOT / ".env")
    except Exception:  # noqa: BLE001  .env 없음/임포트 실패 → 환경변수만.
        pass
    tok, uid = os.environ.get("SLACK_BOT_TOKEN", "").strip(), os.environ.get("SLACK_USER_ID", "").strip()
    return (tok, uid) if tok and uid else None


def build_slack_payload(rec: Mapping[str, Any], channel: str, *, pr_url: str | None,
                        report_rel: str) -> dict[str, Any]:
    sd, out, status = rec["session_date"], rec.get("output") or {}, rec.get("status")
    head = out.get("verdict_line") if status == "accepted" else f"⚠️ 심판 응답 기각(status={status})"
    blocks: list[dict[str, Any]] = [
        {"type": "header", "text": {"type": "plain_text", "text": f"📊 시장 심판 {sd}"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": head}},
    ]
    lines = [f"📊 시장 심판 {sd}: {head}"]
    ps = out.get("plain_summary") if status == "accepted" else None
    if ps:
        plain = [f"{lab}: {x}" for lab, x in zip(PLAIN_SUMMARY_LABELS, ps)]
        blocks.insert(1, {"type": "section", "text": {"type": "mrkdwn", "text": "\n".join(f"• {x}" for x in plain)}})
        lines[1:1] = plain
    for i, p in enumerate(out.get("points") or [] if status == "accepted" else [], 1):
        ev = (p.get("internal_evidence") or [{}])[0]
        line = (f"*{i}. {p.get('title')}* · {STRENGTH_BADGE.get(p.get('evidence_strength'), '?')} · "
                f"{ACTION_KO.get(p.get('suggested_action'), '')}\n{ev.get('metric')}: {ev.get('value')}")
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": line}})
        lines.append(f"{i}. {p.get('title')}")
    codes = ", ".join(sorted({t["code"] for t in rec.get("triggers") or []})) or "-"
    blocks.append({"type": "context", "elements": [{"type": "mrkdwn", "text": f"트리거: {codes}"}]})
    links = [f"리포트: `{report_rel}`"]
    if pr_url:
        blocks.append({"type": "actions", "elements": [
            {"type": "button", "text": {"type": "plain_text", "text": "PR 열기"}, "url": pr_url}]})
        links.insert(0, f"<{pr_url}|PR>")
    blocks.append({"type": "context", "elements": [{"type": "mrkdwn", "text": " · ".join(links)}]})
    return {"channel": channel, "text": "\n".join(lines), "blocks": blocks}


def default_slack_sender(token: str, payload: Mapping[str, Any]) -> dict[str, Any]:
    req = urllib.request.Request(
        SLACK_URL, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError) as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


def send_slack(rec: Mapping[str, Any], *, pr_url: str | None, report_rel: str,
               sender: Callable[[str, Mapping[str, Any]], dict[str, Any]] = default_slack_sender,
               config: tuple[str, str] | None = None) -> str:
    cfg = config if config is not None else slack_config()
    if not cfg:
        return "slack_not_configured"
    resp = sender(cfg[0], build_slack_payload(rec, cfg[1], pr_url=pr_url, report_rel=report_rel))
    return "sent" if resp.get("ok") is True else f"error: {resp.get('error')}"


def _rel(p: Path) -> str:
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)


# ── 오케스트레이션 ────────────────────────────────────────────────────────────
def run(*, offline: bool = False, force: bool = False, dry_run: bool = False,
        input_root: Path | None = None, runs_path: Path = RUNS_FILE, work_dir: Path = WORK_DIR,
        report_dir: Path = REPORT_DIR,
        claude_runner: Callable[..., dict[str, Any]] = default_claude_runner,
        pr_creator: Callable[..., dict[str, Any]] = default_pr_creator,
        pr_closer: Callable[..., dict[str, Any]] = default_pr_closer,
        slack_sender: Callable[[str, Mapping[str, Any]], dict[str, Any]] = default_slack_sender,
        slack_cfg: tuple[str, str] | None = None,
        now: datetime | None = None) -> dict[str, Any]:
    root = input_root or INPUT_ROOT
    loop = root / "data" / "loop"
    decisions = lj._read_jsonl(loop / "decisions.jsonl")
    requests = lj._read_jsonl(loop / "requests.jsonl")
    judgments = lj._read_jsonl(loop / "llm_judgments.jsonl")
    closes = {s: load_closes(s, root) for s in SHOCK_SYMBOLS}
    rec: dict[str, Any] = {"session_date": None, "generated": lj._now_iso(now), "model": MODEL}
    if not decisions:
        rec.update(status="skip", reason="decisions.jsonl 없음")
        return rec          # 세션 키가 없으므로 기록하지 않음.
    sd = str(decisions[-1].get("session_date"))
    rec["session_date"] = sd
    suppressed: list[dict[str, Any]] = []
    run_gate, triggers = evaluate_gate(decisions_rows=decisions, requests_rows=requests,
                                       judgments_rows=judgments, closes=closes,
                                       runs_rows=lj._read_jsonl(runs_path), suppressed=suppressed)
    rec.update(triggers=triggers, gate_open=run_gate, forced=force,
               checked=list(TRIGGER_CODES), suppressed=suppressed)
    if not run_gate and not force:
        rec["status"] = "skip"
        lj._upsert_jsonl(runs_path, rec)
        return rec
    if offline:
        rec["status"] = "gate_only_offline"
        lj._upsert_jsonl(runs_path, rec)
        return rec

    day_dir = work_dir / sd
    bundle_md, sources = build_bundle(session_date=sd, triggers=triggers, decisions_rows=decisions,
                                      requests_rows=requests, judgments_rows=judgments,
                                      closes=closes, root=root, forced=force)
    bundle_path = day_dir / "bundle.md"
    lj._write_text(bundle_path, bundle_md)
    sys_prompt = day_dir / "system_prompt.md"
    lj._write_text(sys_prompt, agent_body())
    schema = output_schema()
    base_prompt = build_task_prompt(bundle_path, sd)
    rec["prompt_hash"] = hashlib.sha256(
        (base_prompt + bundle_md + sys_prompt.read_text(encoding="utf-8")).encode("utf-8")).hexdigest()[:16]
    rec["bundle"] = _rel(bundle_path)

    attempts: list[dict[str, Any]] = []
    prior: list[str] | None = None
    status, output, errs = "error", None, []
    deadline = time.monotonic() + TOTAL_DEADLINE_S
    for attempt in range(1, MAX_ATTEMPTS + 1):
        remaining = deadline - time.monotonic()
        if remaining < 60:
            attempts.append({"attempt": attempt, "result": "no_time"})
            break
        res = claude_runner(build_task_prompt(bundle_path, sd, prior), schema,
                            system_prompt_file=sys_prompt, timeout=remaining)
        entry = {"attempt": attempt, "status": res.get("status"), "error": res.get("error"),
                 "cost_usd": res.get("cost_usd"), "num_turns": res.get("num_turns")}
        if res.get("status") != "ok":
            entry["result"] = "runner_error"
            attempts.append(entry)
            status, errs = "error", [str(res.get("error"))]
            break
        output = res["output"]
        errs = validate(output, sources)
        entry["result"] = "invalid" if errs else "accepted"
        entry["errors"] = errs
        attempts.append(entry)
        if not errs:
            status = "accepted"
            break
        status, prior = "rejected", errs
    rec.update(status=status, attempts=attempts, validation_errors=errs or None, output=output)

    report_path = report_dir / f"{sd}.md"
    report_rel = _rel(report_path)
    if status in ("accepted", "rejected"):
        lj._write_text(report_path, render_report(rec))
        rec["report"] = report_rel
    pr_url = None
    if status in ("accepted", "rejected") and not dry_run:
        pr = pr_creator(sd, report_path, pr_title(rec), pr_body(rec))
        rec["pr_status"], pr_url = pr.get("status"), pr.get("url")
        rec["pr_url"] = pr_url
        if pr.get("status") == "created":
            try:                       # 이전 judge/* draft 정리 — 실패해도 실행은 성공으로 둔다.
                cl = pr_closer(pr_url) or {}
                rec["closed_prs"] = cl.get("closed") or []
                if cl.get("errors"):
                    rec["close_errors"] = cl["errors"]
            except Exception as e:  # noqa: BLE001
                rec["close_errors"] = [f"{type(e).__name__}: {e}"]
        rec["slack_status"] = send_slack(rec, pr_url=pr_url, report_rel=report_rel,
                                         sender=slack_sender, config=slack_cfg)
    else:
        rec["pr_status"] = rec["slack_status"] = "skipped_dry_run" if dry_run else "skipped"
    lj._upsert_jsonl(runs_path, rec)
    return rec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="시장 심판(게이트 + Claude 전문가; 읽기 전용·주문 없음).")
    ap.add_argument("--offline", action="store_true", help="게이트만(LLM/PR/Slack 없음).")
    ap.add_argument("--force", action="store_true", help="게이트 무시하고 실행.")
    ap.add_argument("--dry-run", action="store_true", help="LLM+리포트만, PR/Slack 없음.")
    args = ap.parse_args(argv)
    res = run(offline=args.offline, force=args.force, dry_run=args.dry_run)
    summary = {k: res.get(k) for k in ("session_date", "status", "gate_open", "report",
                                       "pr_status", "pr_url", "slack_status")}
    summary["triggers"] = [t["code"] for t in res.get("triggers") or []]
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
