"""시장 심판(scripts/loop/market_judge.py) 단위테스트 — 네트워크·claude·git 없음(주입)."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "scripts" / "loop", ROOT / "scripts", ROOT / "src"):
    sys.path.insert(0, str(p))

import market_judge as mj  # noqa: E402

D0, D1 = "2026-12-04", "2026-12-07"


def s(state="EVALUATING", z=0.0, dd=0.1, group="retail"):
    return {"state": state, "group": group, "z": z, "dd_ratio": dd}


def day(sd, strategies, rec=None):
    return {"session_date": sd, "strategies": strategies,
            "recommendation": rec or {"retail": {"name": "a", "state": "EVALUATING", "actionable": False}}}


def base_inputs():
    return dict(
        decisions_rows=[day(D0, {"a": s(z=-1.0), "b": s(z=0.5)}),
                        day(D1, {"a": s(z=-1.2), "b": s(z=0.6)})],
        requests_rows=[], judgments_rows=[],
        closes={"QQQ": [(D0, 100.0), (D1, 100.5)], "SPY": []})


def codes(inp):
    run, trig = mj.evaluate_gate(**inp)
    return run, {t["code"] for t in trig}


# ── 게이트 ────────────────────────────────────────────────────────────────────
def test_gate_no_trigger_skips():
    assert codes(base_inputs()) == (False, set())


def test_gate_state_transition():
    inp = base_inputs()
    inp["decisions_rows"][1]["strategies"]["a"]["state"] = "DEMOTED"
    assert codes(inp) == (True, {"STATE_TRANSITION"})


def test_gate_new_high_priority_request_only_when_new():
    inp = base_inputs()
    inp["requests_rows"] = [{"type": "audit", "strategy": "a", "session_date": D1}]
    assert codes(inp) == (True, {"HIGH_PRIORITY_REQUEST"})
    inp["requests_rows"].append({"type": "audit", "strategy": "a", "session_date": D0})
    assert codes(inp) == (False, set())
    inp["requests_rows"].append({"type": "scout", "strategy": None, "priority": "high",
                                 "source": "llm", "session_date": D1})
    assert codes(inp)[1] == {"HIGH_PRIORITY_REQUEST"}


def test_gate_gpt_judge_downgrade_and_stance_change():
    inp = base_inputs()
    inp["judgments_rows"] = [
        {"session_date": D0, "validated": {"stance": "hold_dca", "recommended_strategy": None}},
        {"session_date": D1, "validated": {"stance": "hold_dca", "recommended_strategy": None},
         "downgrades": [{"strategy": "a", "from": "CANDIDATE", "to": "EVALUATING"}]}]
    assert codes(inp) == (True, {"GPT_JUDGE_CHANGE"})
    inp["judgments_rows"][1]["downgrades"] = []
    assert codes(inp) == (False, set())
    inp["judgments_rows"][1]["validated"]["stance"] = "recommend"
    assert codes(inp) == (True, {"GPT_JUDGE_CHANGE"})


def test_gate_live_rec_change():
    inp = base_inputs()
    inp["decisions_rows"][1]["recommendation"] = {
        "retail": {"name": "b", "state": "CANDIDATE", "actionable": True}}
    assert codes(inp) == (True, {"LIVE_REC_CHANGE"})


def test_gate_z_cross_and_jump():
    inp = base_inputs()
    inp["decisions_rows"][1]["strategies"]["a"]["z"] = -2.1      # -1.0 → -2.1: cross + jump
    assert codes(inp) == (True, {"Z_CROSS", "Z_JUMP"})
    inp = base_inputs()
    inp["decisions_rows"][0]["strategies"]["a"]["z"] = -2.5
    inp["decisions_rows"][1]["strategies"]["a"]["z"] = -2.6      # 이미 넘은 상태 → 없음
    assert codes(inp) == (False, set())
    inp["decisions_rows"][1]["strategies"]["b"]["z"] = 1.4       # Δz 0.9 → jump 만
    assert codes(inp) == (True, {"Z_JUMP"})


def test_gate_dd_breach():
    inp = base_inputs()
    inp["decisions_rows"][0]["strategies"]["a"]["dd"] = 0.9
    inp["decisions_rows"][0]["strategies"]["a"]["dd_ratio"] = 0.9
    inp["decisions_rows"][1]["strategies"]["a"]["dd_ratio"] = 1.05
    assert codes(inp) == (True, {"DD_BREACH"})


def test_gate_market_shock_uses_closes_up_to_session():
    inp = base_inputs()
    inp["closes"]["SPY"] = [(D0, 100.0), (D1, 97.5), ("2026-12-08", 120.0)]
    run, trig = mj.evaluate_gate(**inp)
    assert run and [t["code"] for t in trig] == ["MARKET_SHOCK"]
    assert trig[0]["data"]["symbol"] == "SPY" and trig[0]["data"]["ret"] == pytest.approx(-0.025)


# ── 스키마 검증 ───────────────────────────────────────────────────────────────
SOURCES = ["data/loop/decisions.jsonl", "reports/decision_latest.md"]


def good_point(**over):
    p = {"title": "고베타 z 교차", "plain_explanation": "예상보다 성적이 나빠요. 시험 점수가 기대보다 낮은 것과 비슷해요.",
         "why_it_matters": "z 가 -2 를 넘었습니다.",
         "internal_evidence": [{"metric": "z", "value": "-2.1", "source_file": "data/loop/decisions.jsonl"}],
         "external_evidence": [{"claim": "기술주 하락", "url": "https://www.reuters.com/x",
                                "publisher": "Reuters", "published_date": D1, "accessed_date": "2026-12-08"}],
         "evidence_strength": "moderate", "counter_evidence": "표본이 작습니다.",
         "fact_or_inference": "mixed", "suggested_action": "investigate", "user_question": None}
    p.update(over)
    return p


def good_output(**over):
    o = {"verdict_line": "고베타 괴리 확대, 조사 필요", "run_reason": "Z_CROSS",
         "plain_summary": ["고베타 전략이 기대보다 못 했어요.", "큰일은 아니에요.", "지금 할 일은 없어요."],
         "points": [good_point()], "market_context": "맥락",
         "quant_perspective": [{"idea": "모멘텀 크래시", "reference": "Daniel & Moskowitz (2016)",
                                "url": "https://doi.org/10.1016/j.jfineco.2015.12.002"}],
         "not_judged": ["비용 원장 없음"], "confidence": 0.6}
    o.update(over)
    return o


def test_validate_accepts_good():
    assert mj.validate(good_output(), SOURCES) == []


@pytest.mark.parametrize("mut,needle", [
    (lambda p: p["external_evidence"][0].update(url="ftp://x"), "http(s)"),
    (lambda p: p["external_evidence"][0].update(published_date=""), "published_date"),
    (lambda p: p.update(evidence_strength="strong", external_evidence=[]), "strong"),
    (lambda p: p.update(why_it_matters="TQQQ 를 매수하세요."), "주문"),
    (lambda p: p.update(title="실계좌로 전환하세요"), "주문"),
    (lambda p: p["internal_evidence"][0].update(source_file="secret.txt"), "SOURCES"),
    (lambda p: p.update(suggested_action="user_decision", user_question=None), "user_question"),
    (lambda p: p.update(plain_explanation="  "), "plain_explanation"),
    (lambda p: p.pop("plain_explanation"), "plain_explanation"),
])
def test_validate_rejects(mut, needle):
    o = good_output()
    mut(o["points"][0])
    errs = mj.validate(o, SOURCES)
    assert errs and any(needle in e for e in errs), errs


@pytest.mark.parametrize("ps", [[], ["a", "b"], ["a", "b", "c", "d"], ["a", "", "c"], ["a", "b", 3]])
def test_validate_plain_summary(ps):
    errs = mj.validate(good_output(plain_summary=ps), SOURCES)
    assert any("plain_summary" in e for e in errs), errs
    o = good_output()
    del o["plain_summary"]
    assert any("plain_summary" in e for e in mj.validate(o, SOURCES))


def test_validate_strong_with_two_domains_ok():
    p = good_point(evidence_strength="strong")
    p["external_evidence"].append(dict(p["external_evidence"][0], url="https://www.cnbc.com/y"))
    assert mj.validate(good_output(points=[p]), SOURCES) == []


def test_schema_is_strict():
    sc = mj.output_schema()
    assert sc["additionalProperties"] is False
    pt = sc["properties"]["points"]["items"]
    assert pt["additionalProperties"] is False and set(pt["required"]) == set(pt["properties"])
    assert "plain_explanation" in pt["properties"]
    ps = sc["properties"]["plain_summary"]
    assert ps["minItems"] == ps["maxItems"] == 3 and "plain_summary" in sc["required"]


# ── 리포트 ────────────────────────────────────────────────────────────────────
def _rec(status="accepted", out=None):
    return {"session_date": D1, "status": status, "model": mj.MODEL, "prompt_hash": "abc",
            "attempts": [{"attempt": 1}], "output": out if out is not None else good_output(),
            "triggers": [{"code": "Z_CROSS", "detail": "a: z -1→-2.1", "data": {"z_prev": -1, "z": -2.1}}],
            "validation_errors": None if status == "accepted" else ["포인트 1: x"]}


def _order(text):
    return [text.index(h) for h in mj.REPORT_SECTIONS]


@pytest.mark.parametrize("status", ["accepted", "rejected"])
def test_report_section_order_stable(status):
    t = mj.render_report(_rec(status))
    assert t.startswith(f"# 시장 심판 리포트 — {D1} (ET 세션)")
    idx = _order(t)
    assert idx == sorted(idx)
    assert "prompt_hash `abc`" in t and f"status **{status}**" in t
    if status == "accepted":
        assert "🟡중" in t and "[링크](https://www.reuters.com/x)" in t and "**제안: 조사**" in t


def test_report_sources_deduped():
    o = good_output(points=[good_point(), good_point(title="둘째")])
    t = mj.render_report(_rec(out=o))
    src = t[t.index(mj.REPORT_SECTIONS[5]):]
    assert src.count("https://www.reuters.com/x") == 1


# ── 러너 ──────────────────────────────────────────────────────────────────────
def test_claude_argv_is_read_only():
    argv = mj.build_claude_argv("claude", "prompt", mj.output_schema(), Path("/tmp/sp.md"))
    joined = " ".join(argv)
    assert argv[argv.index("--permission-mode") + 1] == "dontAsk"
    assert argv[argv.index("--allowedTools") + 1] == "Read,Grep,Glob,WebSearch,WebFetch"
    assert "Bash" in argv[argv.index("--disallowedTools") + 1]
    assert "--json-schema" in argv and "--no-session-persistence" in argv and "--strict-mcp-config" in argv
    assert "bypass" not in joined.lower() and "dangerously" not in joined


def test_parse_stdout_requires_structured_output():
    assert mj.parse_claude_stdout(json.dumps({"result": "hi"}))["status"] == "error"
    assert mj.parse_claude_stdout("not json")["status"] == "error"
    ok = mj.parse_claude_stdout(json.dumps({"structured_output": {"a": 1}, "total_cost_usd": 0.1}))
    assert ok["status"] == "ok" and ok["output"] == {"a": 1}


def test_agent_body_strips_frontmatter():
    body = mj.agent_body()
    assert body.startswith("<role>") and "tools:" not in body.split("\n")[0]


# ── Slack ─────────────────────────────────────────────────────────────────────
def test_slack_payload_and_send():
    rec = _rec()
    pl = mj.build_slack_payload(rec, "U123", pr_url="https://github.com/x/pull/1", report_rel="reports/judge/x.md")
    assert pl["channel"] == "U123" and pl["text"]
    assert pl["blocks"][0]["text"]["text"] == f"📊 시장 심판 {D1}"
    assert any(b["type"] == "actions" for b in pl["blocks"])
    sent = []
    st = mj.send_slack(rec, pr_url=None, report_rel="r", config=("xoxb-t", "U1"),
                       sender=lambda tok, p: sent.append((tok, p)) or {"ok": True})
    assert st == "sent" and sent[0][0] == "xoxb-t"
    assert mj.send_slack(rec, pr_url=None, report_rel="r", config=("t", "U"),
                         sender=lambda t, p: {"ok": False, "error": "x"}) == "error: x"


def test_slack_not_configured(monkeypatch):
    monkeypatch.setattr(mj, "slack_config", lambda: None)
    assert mj.send_slack(_rec(), pr_url=None, report_rel="r",
                         sender=lambda t, p: pytest.fail("no send")) == "slack_not_configured"


# ── 오케스트레이션(가짜 러너·PR·Slack) ────────────────────────────────────────
def _fixture_root(tmp_path, trigger=True):
    loop = tmp_path / "in" / "data" / "loop"
    loop.mkdir(parents=True)
    inp = base_inputs()
    if trigger:
        inp["decisions_rows"][1]["strategies"]["a"]["state"] = "DEMOTED"
    (loop / "decisions.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in inp["decisions_rows"]), encoding="utf-8")
    return tmp_path / "in"


def _run(tmp_path, root, **kw):
    return mj.run(input_root=root, runs_path=tmp_path / "runs.jsonl", work_dir=tmp_path / "work",
                  report_dir=mj.ROOT / "reports" / "judge" / "_test_tmp", **kw)


@pytest.fixture(autouse=True)
def _cleanup():
    yield
    import shutil
    shutil.rmtree(mj.ROOT / "reports" / "judge" / "_test_tmp", ignore_errors=True)


def test_run_skip_records_and_never_calls(tmp_path):
    root = _fixture_root(tmp_path, trigger=False)
    res = _run(tmp_path, root, claude_runner=lambda *a, **k: pytest.fail("no llm"))
    assert res["status"] == "skip" and res["checked"] == list(mj.TRIGGER_CODES)
    assert json.loads((tmp_path / "runs.jsonl").read_text())["status"] == "skip"


def test_run_offline_gate_only(tmp_path):
    res = _run(tmp_path, _fixture_root(tmp_path), offline=True,
               claude_runner=lambda *a, **k: pytest.fail("no llm"))
    assert res["status"] == "gate_only_offline" and res["triggers"]


def test_run_accepted_creates_pr_and_slack(tmp_path):
    calls = {"pr": 0}

    def pr(sd, path, title, body):
        calls["pr"] += 1
        assert path.exists() and title.startswith(f"심판 리포트 {D1}: ")
        return {"status": "created", "url": "https://github.com/x/pull/9"}

    res = _run(tmp_path, _fixture_root(tmp_path),
               claude_runner=lambda *a, **k: {"status": "ok", "output": good_output(
                   points=[good_point(internal_evidence=[{"metric": "z", "value": "1",
                                                          "source_file": "data/loop/decisions.jsonl"}])])},
               pr_creator=pr, slack_cfg=("xoxb", "U1"), slack_sender=lambda t, p: {"ok": True})
    assert res["status"] == "accepted" and calls["pr"] == 1
    assert res["pr_url"].endswith("/9") and res["slack_status"] == "sent"
    assert (tmp_path / "work" / D1 / "bundle.md").exists()
    assert "xoxb" not in (tmp_path / "runs.jsonl").read_text()


def test_run_rejected_after_two_attempts(tmp_path):
    prompts = []

    def runner(prompt, schema, **kw):
        prompts.append(prompt)
        bad = good_output()
        bad["points"][0]["external_evidence"][0]["url"] = "nope"
        return {"status": "ok", "output": bad}

    res = _run(tmp_path, _fixture_root(tmp_path), dry_run=True, claude_runner=runner,
               pr_creator=lambda *a: pytest.fail("no pr in dry-run"))
    assert res["status"] == "rejected" and len(prompts) == mj.MAX_ATTEMPTS
    assert "위반" in prompts[1] and res["pr_status"] == "skipped_dry_run"
    assert Path(mj.ROOT / res["report"]).exists()


def test_run_runner_error_no_report(tmp_path):
    res = _run(tmp_path, _fixture_root(tmp_path),
               claude_runner=lambda *a, **k: {"status": "error", "error": "structured_output 없음"},
               pr_creator=lambda *a: pytest.fail("no pr on error"))
    assert res["status"] == "error" and "report" not in res


def test_runner_never_passes_api_key(monkeypatch):
    """구독 로그인만 — ANTHROPIC_API_KEY/AUTH_TOKEN 은 claude 하위 프로세스에 넘기지 않는다."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "tok-test")
    seen = {}

    def fake_run(argv, **kw):
        seen["env"] = kw.get("env")
        raise OSError("stop")

    monkeypatch.setattr(mj.subprocess, "run", fake_run)
    monkeypatch.setattr(mj, "claude_bin", lambda: "claude")
    mj.default_claude_runner("p", {}, system_prompt_file=Path("x.md"), timeout=5)
    assert "ANTHROPIC_API_KEY" not in seen["env"]
    assert "ANTHROPIC_AUTH_TOKEN" not in seen["env"]


def test_forced_run_marks_trigger_table():
    md, _ = mj.build_bundle(session_date="2026-12-07", triggers=[], decisions_rows=[],
                            requests_rows=[], judgments_rows=[], closes={}, forced=True)
    assert "| FORCED |" in md
    rep = mj.render_report({"session_date": "2026-12-07", "status": "rejected",
                            "triggers": [], "forced": True, "output": {}})
    assert "| FORCED |" in rep


# ── 게이트 노이즈 억제 ────────────────────────────────────────────────────────
def gate(inp, **kw):
    sup: list = []
    run, trig = mj.evaluate_gate(**inp, suppressed=sup, **kw)
    return run, {t["code"] for t in trig}, sup


def test_live_rec_non_actionable_swap_suppressed_but_actionable_triggers():
    obs = lambda n: {"retail": {"name": n, "state": "EVALUATING", "actionable": False}}  # noqa: E731
    inp = base_inputs()
    inp["decisions_rows"][0]["recommendation"] = obs("a")
    inp["decisions_rows"][1]["recommendation"] = obs("b")
    run, cs, sup = gate(inp)
    assert not run and cs == set()
    assert sup[0]["code"] == "LIVE_REC_CHANGE" and sup[0]["reason"].startswith("mechanical")
    # 어느 한쪽이 actionable 이면 트리거(이전 쪽이 actionable 이었다가 사라진 경우 포함)
    inp["decisions_rows"][0]["recommendation"] = {
        "retail": {"name": "a", "state": "CANDIDATE", "actionable": True}}
    assert gate(inp)[:2] == (True, {"LIVE_REC_CHANGE"})


def test_z_cross_with_unchanged_cum_suppressed():
    inp = base_inputs()
    for i, z in ((0, -1.97), (1, -2.02)):
        inp["decisions_rows"][i]["strategies"]["a"].update(z=z, cum=-0.30426)
    run, cs, sup = gate(inp)
    assert not run and cs == set()
    assert {x["code"] for x in sup} == {"Z_CROSS"} and sup[0]["reason"] == "mechanical:cum_unchanged"
    # cum 이 움직였으면 그대로 트리거
    inp["decisions_rows"][1]["strategies"]["a"]["cum"] = -0.31
    assert gate(inp)[:2] == (True, {"Z_CROSS"})


def test_z_jump_with_unchanged_cum_suppressed():
    inp = base_inputs()
    inp["decisions_rows"][0]["strategies"]["b"].update(z=0.5, cum=0.1)
    inp["decisions_rows"][1]["strategies"]["b"].update(z=1.4, cum=0.1 + 1e-12)
    run, cs, sup = gate(inp)
    assert not run and sup[0]["code"] == "Z_JUMP"


def test_high_priority_dropped_when_only_mechanical_z_suppressed():
    inp = base_inputs()
    for i, z in ((0, -1.97), (1, -2.02)):
        inp["decisions_rows"][i]["strategies"]["a"].update(z=z, cum=-0.3)
    inp["requests_rows"] = [{"type": "investigate_divergence", "strategy": "a", "session_date": D1}]
    run, cs, sup = gate(inp)
    assert not run and cs == set()
    assert {x["code"] for x in sup} == {"Z_CROSS", "HIGH_PRIORITY_REQUEST"}
    # 같은 전략에 다른 트리거(상태 전이)가 남으면 고우선 요청도 유지
    inp["decisions_rows"][1]["strategies"]["a"]["state"] = "DEMOTED"
    assert gate(inp)[1] == {"STATE_TRANSITION", "HIGH_PRIORITY_REQUEST"}
    # 다른 종류의 요청(audit)은 건드리지 않음
    inp = base_inputs()
    for i, z in ((0, -1.97), (1, -2.02)):
        inp["decisions_rows"][i]["strategies"]["a"].update(z=z, cum=-0.3)
    inp["requests_rows"] = [{"type": "audit", "strategy": "a", "session_date": D1}]
    assert gate(inp)[1] == {"HIGH_PRIORITY_REQUEST"}


def _runs(sd, codes_data, status="accepted"):
    return {"session_date": sd, "status": status,
            "triggers": [{"code": c, "detail": "", "data": d} for c, d in codes_data]}


def test_cooldown_hit_miss_and_exemptions():
    inp = base_inputs()
    inp["decisions_rows"][1]["strategies"]["a"]["z"] = -2.1      # Z_CROSS + Z_JUMP (a)
    inp["decisions_rows"][1]["strategies"]["a"]["state"] = "DEMOTED"
    inp["closes"]["SPY"] = [(D0, 100.0), (D1, 97.0)]
    recent = [_runs("2026-12-02", [("Z_CROSS", {"strategy": "a"}), ("Z_JUMP", {"strategy": "b"}),
                                   ("STATE_TRANSITION", {"strategy": "a"}),
                                   ("MARKET_SHOCK", {"symbol": "SPY"})])]
    run, cs, sup = gate(inp, runs_rows=recent)
    # Z_CROSS(a) 쿨다운, Z_JUMP(a)는 키가 달라 통과, 면제 코드는 통과
    assert cs == {"Z_JUMP", "STATE_TRANSITION", "MARKET_SHOCK"}
    assert [(x["code"], x["reason"]) for x in sup] == [("Z_CROSS", "cooldown:7d")]
    # 7일 초과·skip/offline 행·미래·오늘 행은 쿨다운에 안 걸림
    old = [_runs("2025-11-30", [("Z_CROSS", {"strategy": "a"})]),
           _runs("2026-12-03", [("Z_CROSS", {"strategy": "a"})], status="skip"),
           _runs("2026-12-03", [("Z_CROSS", {"strategy": "a"})], status="gate_only_offline"),
           _runs(D1, [("Z_CROSS", {"strategy": "a"})])]
    assert "Z_CROSS" in gate(inp, runs_rows=old)[1]
    # 정확히 7일 전은 쿨다운 안, 8일 전은 밖
    edge = lambda d: [_runs(d, [("Z_CROSS", {"strategy": "a"})])]  # noqa: E731
    assert "Z_CROSS" not in gate(inp, runs_rows=edge("2026-11-30"))[1]
    assert "Z_CROSS" in gate(inp, runs_rows=edge("2026-11-29"))[1]
    # runs_rows 미지정이면 쿨다운 없음
    assert "Z_CROSS" in gate(inp)[1]


def test_run_records_suppressed_and_uses_cooldown_log(tmp_path):
    root = _fixture_root(tmp_path, trigger=False)
    loop = root / "data" / "loop"
    rows = [json.loads(x) for x in (loop / "decisions.jsonl").read_text().splitlines()]
    rows[1]["strategies"]["a"]["z"] = -2.1
    (loop / "decisions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (tmp_path / "runs.jsonl").write_text(
        json.dumps(_runs("2026-12-02", [("Z_CROSS", {"strategy": "a"}), ("Z_JUMP", {"strategy": "a"})])) + "\n")
    res = _run(tmp_path, root, claude_runner=lambda *a, **k: pytest.fail("no llm"))
    assert res["status"] == "skip" and res["triggers"] == []
    assert {x["reason"] for x in res["suppressed"]} == {"cooldown:7d"}
    last = json.loads((tmp_path / "runs.jsonl").read_text().splitlines()[-1])
    assert last["session_date"] == D1 and len(last["suppressed"]) == 2


# ── 가독성: 숫자 반올림·용어 풀이·한눈에 보기 ────────────────────────────────
def test_round_floats():
    assert mj.round_floats("z -1.9695846641299515 → -2.0215249264521344") == "z -1.97 → -2.02"
    assert mj.round_floats("cum 0.0123456789 / DD 0.94 / n=51 / 12.5") == "cum 0.0123 / DD 0.94 / n=51 / 12.5"
    assert mj.round_floats(None) == ""


def test_report_rounds_long_floats_and_trigger_values():
    rec = _rec(out=good_output(points=[good_point(
        why_it_matters="z 는 -1.9695846641299515 였습니다.",
        internal_evidence=[{"metric": "z", "value": "-0.3042598208426448",
                            "source_file": "data/loop/decisions.jsonl"}])]))
    rec["triggers"][0]["data"] = {"z_prev": -1.9695846641299515, "z": -2.0215249264521344,
                                  "frm": {"name": "a", "state": "EVALUATING", "actionable": False}}
    t = mj.render_report(rec)
    assert "z_prev=-1.97, z=-2.02, frm=a(EVALUATING)" in t
    assert "-0.3043" in t and "1.9695846" not in t and "0.30425982" not in t


def test_report_summary_and_plain_explanation_placement():
    t = mj.render_report(_rec())
    i_verdict, i_sum, i_sec1 = t.index("> 고베타"), t.index("## 한눈에 보기"), t.index(mj.REPORT_SECTIONS[0])
    assert i_verdict < i_sum < i_sec1
    assert "- **오늘 무슨 일이 있었나** — 고베타 전략이 기대보다 못 했어요." in t
    assert "- **내가 할 일** — 지금 할 일은 없어요." in t
    assert t.index("**쉽게 말하면** —") < t.index("**왜 중요한가**")
    r = mj.render_report(_rec("rejected"))
    assert "## 한눈에 보기" not in r and "쉽게 말하면" not in r


def test_glossary_only_present_terms_and_last():
    t = mj.render_report(_rec())            # 본문에 z, 게이트 코드 Z_CROSS 가 있음
    g = t[t.index("## 용어 풀이"):]
    assert t.index("## 용어 풀이") > t.index(mj.REPORT_SECTIONS[5])
    assert "- **z** —" in g and "- **Z_CROSS** —" in g
    for absent in ("MDD", "dd_ratio", "EVALUATING", "DEMOTED", "RETIRED", "actionable", "cum"):
        assert f"- **{absent}" not in g
    o = good_output(market_context="MDD 와 dd_ratio, DD비율, EVALUATING·DEMOTED·RETIRED·PROMOTED, "
                    "actionable, 관찰 선두, 페이퍼, 게이트, cum 을 봤습니다.")
    g2 = mj.render_report(_rec(out=o))
    for term in ("MDD", "dd_ratio / DD비율", "EVALUATING", "DEMOTED", "RETIRED", "actionable",
                 "관찰 선두", "페이퍼", "게이트", "cum"):
        assert f"- **{term}** —" in g2, term
    assert "PROMOTED" not in g2.split("## 용어 풀이")[1]   # 코드에 없는 상태명은 풀이하지 않음
    assert mj.render_glossary("아무 용어도 없는 문장") == []
    # z 정규식은 다른 단어 속 z 나 Z_CROSS 에 반응하지 않음
    assert mj.render_glossary("Z_CROSS size amazing") [2].startswith("- **Z_CROSS**")


def test_slack_payload_has_plain_summary_on_top():
    pl = mj.build_slack_payload(_rec(), "U1", pr_url=None, report_rel="r")
    assert pl["blocks"][0]["type"] == "header"
    top = pl["blocks"][1]["text"]["text"]
    assert top.count("•") == 3 and "고베타 전략이 기대보다 못 했어요." in top
    assert "고베타 전략이 기대보다 못 했어요." in pl["text"].splitlines()[1]


# ── 이전 draft PR 정리 ────────────────────────────────────────────────────────
class _CP:
    def __init__(self, rc=0, out="", err=""):
        self.returncode, self.stdout, self.stderr = rc, out, err


def test_default_pr_closer_closes_only_old_judge_prs():
    calls = []

    def sh(argv, cwd, timeout=0):
        calls.append(list(argv))
        if argv[:3] == ["gh", "pr", "list"]:
            return _CP(out=json.dumps([
                {"number": 9, "headRefName": "judge/2026-12-09"},   # 새 PR(제외)
                {"number": 7, "headRefName": "judge/2026-12-08"},
                {"number": 5, "headRefName": "judge/2026-12-07"},
                {"number": 6, "headRefName": "feat/other"}]))
        return _CP(rc=1, err="boom") if argv[3] == "5" else _CP()

    res = mj.default_pr_closer("https://github.com/x/y/pull/9", sh=sh)
    assert res["closed"] == [7] and len(res["errors"]) == 1 and "#5" in res["errors"][0]
    closes = [c for c in calls if c[:3] == ["gh", "pr", "close"]]
    assert [c[3] for c in closes] == ["7", "5"]
    assert all("--delete-branch" in c and "새 리포트 #9로 대체되어 닫습니다" in c for c in closes)
    bad = mj.default_pr_closer("not a url", sh=sh)
    assert bad["closed"] == [] and bad["errors"]
    assert mj.default_pr_closer("https://x/pull/1", sh=lambda *a, **k: _CP(rc=1, err="e"))["closed"] == []


def _accepted_run(tmp_path, **kw):
    return _run(tmp_path, _fixture_root(tmp_path),
                claude_runner=lambda *a, **k: {"status": "ok", "output": good_output()},
                slack_cfg=("xoxb", "U1"), slack_sender=lambda t, p: {"ok": True}, **kw)


def test_run_closes_old_prs_only_for_newly_created(tmp_path):
    seen = []
    res = _accepted_run(tmp_path, pr_creator=lambda *a: {"status": "created", "url": "https://x/pull/9"},
                        pr_closer=lambda url: seen.append(url) or {"closed": [7, 5], "errors": []})
    assert seen == ["https://x/pull/9"] and res["closed_prs"] == [7, 5]
    seen.clear()
    (tmp_path / "second").mkdir()
    _accepted_run(tmp_path / "second", pr_creator=lambda *a: {"status": "exists", "url": "https://x/pull/9"},
                  pr_closer=lambda url: seen.append(url) or {})
    assert seen == []


def test_run_tolerates_pr_closer_failure(tmp_path):
    def boom(url):
        raise RuntimeError("gh down")

    res = _accepted_run(tmp_path, pr_creator=lambda *a: {"status": "created", "url": "https://x/pull/9"},
                        pr_closer=boom)
    assert res["status"] == "accepted" and res["slack_status"] == "sent"
    assert "gh down" in res["close_errors"][0]


def _fake_sh_factory(calls, *, create_rc, edit_rc=0):
    def fake_sh(argv, cwd, timeout=120.0):
        calls.append(list(argv))
        rc, out = 0, ""
        if argv[:3] == ["gh", "pr", "create"]:
            rc, out = create_rc, "https://x/pull/9\n" if create_rc == 0 else ""
        elif argv[:3] == ["gh", "pr", "view"]:
            out = "https://x/pull/9\n"
        elif argv[:3] == ["gh", "pr", "edit"]:
            rc = edit_rc
        return mj.subprocess.CompletedProcess(argv, rc, out, "boom" if rc else "")
    return fake_sh


def _pr_creator_env(monkeypatch, tmp_path, fake_sh):
    monkeypatch.setattr(mj, "_sh", fake_sh)
    monkeypatch.setattr(mj, "PR_WORKTREE", tmp_path / "wt")
    rep = tmp_path / "rep.md"
    rep.write_text("x", encoding="utf-8")
    return rep


def test_pr_creator_existing_pr_gets_title_body_updated(monkeypatch, tmp_path):
    calls = []
    rep = _pr_creator_env(monkeypatch, tmp_path, _fake_sh_factory(calls, create_rc=1))
    res = mj.default_pr_creator("2026-12-07", rep, "T", "B")
    assert res == {"status": "updated", "url": "https://x/pull/9"}
    edit = [c for c in calls if c[:3] == ["gh", "pr", "edit"]]
    assert edit == [["gh", "pr", "edit", "judge/2026-12-07", "--title", "T", "--body", "B"]]


def test_pr_creator_edit_failure_keeps_exists(monkeypatch, tmp_path):
    rep = _pr_creator_env(monkeypatch, tmp_path, _fake_sh_factory([], create_rc=1, edit_rc=1))
    res = mj.default_pr_creator("2026-12-07", rep, "T", "B")
    assert res["status"] == "exists" and "edit" in res["detail"]


def test_pr_creator_new_pr_does_not_edit(monkeypatch, tmp_path):
    calls = []
    rep = _pr_creator_env(monkeypatch, tmp_path, _fake_sh_factory(calls, create_rc=0))
    assert mj.default_pr_creator("2026-12-07", rep, "T", "B")["status"] == "created"
    assert not [c for c in calls if c[:3] == ["gh", "pr", "edit"]]


def test_run_updated_pr_does_not_close_old_prs(tmp_path):
    seen = []
    res = _accepted_run(tmp_path, pr_creator=lambda *a: {"status": "updated", "url": "https://x/pull/9"},
                        pr_closer=lambda url: seen.append(url) or {})
    assert seen == [] and res["pr_status"] == "updated" and res["slack_status"] == "sent"
