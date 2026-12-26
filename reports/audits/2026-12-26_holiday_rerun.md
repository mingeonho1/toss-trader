# 감사 2026-12-26 — 성탄 휴장일 재실행: forward 장부 스냅샷 추가(A) · CANDIDATE 5연속 카운터(B)

- 감사관: auditor (반박 시도). 이번 세션에서는 python 실행이 막혀 있었다(M6). 그래서 코드 읽기와 `git show`/`git diff`(origin/paper-log 309512f vs 2e37609)로만 판단했다.
- 대상: `scripts/forward_paper_compare.py`, `scripts/forward_lifecycle_paper.py`, `scripts/daily_scoreboard.py`, `scripts/loop/daily_decision.py`, `scripts/loop/market_judge.py`, `src/toss_trader/paperlab.py`, `docs/loop/decision_rules.md`, `docs/loop/decisions/2026-12-25.md`
- 수정한 파일은 없다(src, 장부, 실험 파일 모두).

## 종합 판정

| 감사 | 주장 | 판정 |
|---|---|---|
| A | 휴장일 재실행으로 forward_paper/forward_lifecycle에 12-26 행이 추가됐지만 결정 엔진 판정에는 영향이 없다 | **CONFIRMED(무해)**. 부수 결함 3건은 표시용 장부에만 해당하며 수정 제안만 적는다 |
| B | CANDIDATE 조건 6종이 1/5일째이고 12-31 세션에 첫 CANDIDATE가 나온다 | **CONFIRMED**. 각주 1건: LIVE_READY 최초 시점은 02-01이 아니라 02-05 세션이다 |

---

## 감사 A — forward 장부의 휴장일 행

### A1. 세션 키는 무엇인가 → ET 거래일이 아니라 "달력일(KST)"이다

| 장부 | 키 생성 코드 | 실제 의미 |
|---|---|---|
| forward_paper | `forward_paper_compare.py:165-177` `_market_session()` → 토스 `get_market_calendar("US")["today"]["date"]`. offline이면 `date.today()` | 실행 시각(06:25 KST)의 **KST 날짜**다. 그 날짜의 미국장이 휴장/주말이면 `regular_market: null`. 가격은 직전 ET 세션 종료 후의 실시세(애프터/오버나이트 호가)다 |
| forward_lifecycle | `forward_lifecycle_paper.py:241` `today = date.today()` (러너 로컬 = KST) | KST 달력일이다 |

근거(origin/paper-log 스냅샷, ts(UTC) → session_date):
- `2026-12-24T21:26Z → 12-25 (regular_market null, QQQ 679.52)` 이 행은 ET 12-24 반일장이 끝난 뒤의 가격이다.
- `2026-12-25T21:25Z → 12-26 (null, QQQ 679.75)` 이 행은 **ET 12-25 휴장 중** 호가다. 이번 감사 대상 행이다.
- `2026-11-25T21:26Z → 11-26 (null)`, `2026-11-26T21:25Z → 11-27 (regular_market 있음)`. 즉 라벨은 "다가올 미국 세션의 날짜"이고, 가격은 직전 세션 것이다.

결론: **매일 한 행씩 추가된다. 휴장일만의 특이 동작이 아니다.** 09-28 이후 10-04와 10-18 두 날을 빼면 모든 달력일(토·일 포함)에 행이 있다. 11-26/11-27(추수감사절), 12-25/12-26(성탄), 그리고 모든 주말에서 같은 패턴을 확인했다. 2026-07-03과 09-07(노동절)은 장부 시작일(2026-09-28)보다 앞이라 확인할 수 없다.
- live 경로(`else: snaps.append(snap)`, `forward_paper_compare.py:671-672`, `forward_lifecycle_paper.py:305-306`)에는 **dedupe가 없다**. 그래서 같은 라벨의 행이 중복된다(12-05 ×2, 12-08 ×3, 09-29/09-30 ×3). dedupe는 `--offline-cache` 경로에만 있다.

### A2. 결정 엔진에 들어가는가 → 들어가지 않는다

| 소비자 | 읽는 것 | forward_* 사용 여부 |
|---|---|---|
| `daily_decision.py` (상태 전이·n·z·초과수익·DD비) | `data/paperlab/{name}/state.json`의 `equity` 곡선뿐이다(`load_unit_curve`, L128-144) | **없음**(grep 0건) |
| paperlab 장부 전진 | `paperlab.py` `advance()`가 캐시 일봉의 거래일(`master_dates`)만 돈다. 멱등 조건은 `d <= last_date` 스킵이다 | 없음. qqq_bh 곡선에 2026-11-26과 12-25가 **없다**. `last_date=2026-12-24` |
| `market_judge.evaluate_gate` | `decisions.jsonl` 마지막 두 행, requests, judgments, closes | 없음. `forward_paper_latest.md`는 게이트가 열린 뒤 LLM 번들의 **참고 텍스트**로만 들어간다(L284-321). 이번 사이클은 결정론 diff가 없어 트리거가 생길 수 없다 |
| `daily_scoreboard.py` | `forward_paper_books`/`forward_lifecycle_books` → 대시보드 표시와 `scoreboard_history.jsonl` | 표시와 이력 기록뿐이다. 판정 입력이 아니다 |

실측 멱등성: `git diff --word-diff 2e37609 309512f -- state/loop/decisions.jsonl state/loop/decision_state.json`의 변경 토큰은 **`generated` 타임스탬프 2개뿐이다.** 모든 전략의 state, n, cum, excess, z, dd_ratio가 비트 단위로 같다.

→ **이중 집계도, 노이즈 유입도 없다. 판정은 바뀌지 않는다.**

### A3. 반박 시도 중 발견한 부수 결함(판정 무관, forward 장부 자체의 품질 문제)

1. **통계가 달력일 표본으로 계산된다.** `_daily_stats`(L422-454)는 세션 라벨별 마지막 행으로 수익률을 만들고 `sqrt(252)`로 연환산한다. 그런데 주말과 휴장 행이 끼어 있어 관측이 주 7개다. 이 행들의 수익률은 0 근처의 호가 드리프트다(예: 12-12→12-13 +0.18%, 12-25→12-26 +0.034%). 그래서 표시되는 Sharpe와 `daily_n`이 왜곡되고, MDD는 비세션 호가 저점을 잡을 수 있다. TWR은 연쇄곱이라 다음 거래일 행에서 거의 상쇄된다. 리포트 스스로 "statistical ranking 아님"이라고 밝히고 있어 영향은 표시 수준에 그친다.
2. **비세션 가상 체결이 있다.** `dual_momentum`의 월 리밸런스가 `dt=2026-11-01`(KST 일요일 = ET 토요일 호가)에 QQQ→IWM으로 체결됐다. 신호 기간 키(`_period_key(today, ...)`)가 KST 달력일이라 월 경계가 주말에 걸리면 비세션 호가로 체결된다. `sma_cross`(일간 신호)도 휴장일마다 `signal.period`가 갱신된다(12-26). 현재는 현금 상태라 체결은 없었다. lifecycle도 매 실행 `_step_lifecycle`로 리밸런스를 판단한다. 체결가 기준(종가 vs 호가)이 일관되지 않고, 이 장부가 비용·회전율 관찰용이라는 목적을 조금 오염시킨다.
3. **live 경로에 중복 스냅샷이 쌓인다.** 수동이나 watch 재실행이 그대로 누적된다. 통계 계산 쪽에서는 라벨별 마지막 행만 써서 무해하지만, 파일이 커지고 `snapshots[-2000:]` 절단이 앞당겨진다.

### A4. src/scripts 변경 제안(수정하지 않음, 제안만)

- (P1) `_market_session`: `regular_market is None`(비세션)이면 **스냅샷을 추가하지 않는다**. 또는 `session_kind="non_session"` 플래그를 달고 `_daily_records`에서 제외한다. 세션 라벨은 `daily_scoreboard.latest_completed_us_session(now_utc)`(ET 완료 세션)으로 통일해 paperlab·decision과 같은 키 공간을 쓴다.
- (P2) live 경로에도 offline과 같은 날짜키 upsert를 적용한다. 같은 세션 라벨이면 교체한다. lifecycle도 마찬가지다.
- (P3) 신호와 적립의 기간 키(`_period_key`, `_period`)를 ET 완료 세션 날짜에서 만든다. 비세션 실행에서는 `_rebalance`/`_step_lifecycle` 체결을 건너뛴다.
- 이 셋은 표시 장부 품질 개선이며, 결정 엔진·판정과는 독립이다. 우선순위는 낮다.

---

## 감사 B — CANDIDATE '5연속' 카운터

### B1. 저장 위치 → 어디에도 저장되지 않는다. 매 실행마다 paperlab 곡선을 전량 리플레이해 재계산한다

- `daily_decision.py:252-315` `replay_strategy()`: 지역변수 `cand_true`가 세션마다 `candidate_condition(m)`이 참이면 +1, 거짓이면 0으로 리셋된다. `cand_true >= K(=5)`이면 CANDIDATE가 된다. `decision_state.json`과 `decisions.jsonl`은 **출력일 뿐이고 입력으로 읽지 않는다.** 카운터 증분의 단위는 실행 횟수가 아니라 **paperlab `equity` 곡선의 행(=ET 거래일)**이다.
- `decision_rules.md:27, 58-68`(사전등록): "세션 날짜 = 장부 곡선의 마지막 거래일(ET)", "상태는 각 전략의 전체 곡선을 세션순으로 리플레이", K=5 연속. 코드와 일치한다.

### B2. 휴장일 재실행이 카운터를 2로 올리는가 → 올리지 않는다

- paperlab 곡선의 마지막 행은 여전히 2026-12-24다(12-25 행 없음, A2 참조). 따라서 리플레이 길이 n=63이 그대로이고, `cand_true`도 같은 값으로 재계산된다.
- 실측: 12-24 decisions 행이 `generated`만 바뀌고 동일하다(A2). 카운터가 2가 됐다면 리플레이 결과가 달라야 하는데 입력이 같으므로 불가능하다.
- forward_* 장부의 12-26 행은 이 경로에 아예 들어가지 않는다.

### B3. "6종 1/5" 재검증(12-24 decisions 행, origin/paper-log)

조건: n≥63 ∧ excess_qqq>0 ∧ z>−1 ∧ DD비≤1.0. 이전 상태가 WARMUP 또는 EVALUATING이어야 한다(DEMOTED/RETIRED는 다른 분기).

| 전략 | 상태 | n | 초과 | z | DD비 | 조건 |
|---|---|---:|---:|---:|---:|---|
| mom_top5_ndx | EVALUATING | 63 | +17.40% | 0.74 | 0.13 | 참 |
| ftlt_1x | EVALUATING | 63 | +6.50% | 0.60 | 0.52 | 참 |
| ep_gap_swing | EVALUATING | 63 | +3.67% | 0.38 | 0.16 | 참 |
| holy_grail | EVALUATING | 63 | +28.53% | 0.66 | 0.72 | 참 |
| hot_rvol_swing | EVALUATING | 63 | +11.38% | 0.52 | 0.03 | 참 |
| overnight_tqqq | EVALUATING | 63 | +2.42% | 0.69 | 0.28 | 참 |
| qqq_bh(벤치) | EVALUATING | 63 | 0.00% | 0.00 | 0.57 | 거짓(초과>0 아님) |
| overnight_qqq | EVALUATING | 63 | −1.20% | 1.03 | 0.15 | 거짓 |
| 그 외 EVALUATING(ftlt, lrs200_qqq, nine_sig, rsi2_tqqq, voltarget_3x) | | 63 | 음수 | | | 거짓 |

- 12-23 세션에서는 n=62<63이라 조건이 거짓이었고 `cand_true=0`으로 리셋됐다. 12-24가 첫 참이다. 그래서 6종 모두 **1/5가 맞다.** 6종이라는 수와 명단도 메모 D3 표와 일치한다.
- 남은 세션: 12-28(2), 12-29(3), 12-30(4), 12-31(5). 2026-12-31(목)은 정상 거래일이므로 **조건이 유지되면 12-31 세션에 첫 CANDIDATE**가 되고, 2027-01-01 06:35 KST 발행본에 반영된다. 메모의 기술은 맞다.
- 위험: 지연 봉 대기(`paperlab.py:61-66`, LATE_BAR_WAIT)로 12-31 봉이 늦게 들어오면 CANDIDATE 표기도 한 발행 늦어질 수 있다. 판정이 아니라 발행 시점만 늦어진다.

### B4. 각주(판정 불변): LIVE_READY 최초 시점

`layer_live_ready`(L319-344)는 `cand_consec ≥ 21`인 세션부터 그룹 1위 streak을 센다. streak이 K=5가 되어야 LIVE_READY다. 따라서 최초 시점은 21번째가 아니라 **25번째 CANDIDATE 세션**이다. 12-31을 1번째로 세고 01-01과 01-18 휴장을 빼면, 21번째가 2027-02-01이고 **25번째가 2027-02-05 세션**이다. 메모의 "빨라도 2027-02 초"는 여전히 참이다. "21번째 세션 2027-02-01"이라는 기술은 LIVE_READY 시점으로 읽히지 않게 다음 메모에서 "02-05 세션(02-06 KST 발행)"으로 정정하기를 권고한다.

---

## 점검 체크리스트(이 프로젝트 고유 인공물)

| 항목 | 이번 대상 해당 여부 |
|---|---|
| 비용 오인 / 시장 vs 코호트 ATH / 종점 절단 / 배당 이중계산 / 생존편향 / 유효표본 / 레짐 / MOC / 다중검정 | 해당 없음. 운영 멱등성 감사이며, 수익 주장을 검증하는 감사가 아니다 |
| 이중 집계 | forward_* → 결정 엔진 경로가 없어서 해당 없음. forward 장부 내부의 중복 행은 통계에서 라벨별 dedupe된다 |
| 세션 키 혼동 | **발견.** forward_*는 KST 달력일, paperlab/decision은 ET 거래일이다. 표시 장부에만 해당한다(A3, A4) |

## 재실험 요청

없음. 두 감사 모두 CONFIRMED이며 재실험이 필요한 판정 변경은 없다. A4의 P1~P3는 운영 개선 제안이다. 메인 루프가 판단해 별도 구현 작업으로 넘기면 되고, experimenter 재실험 대상은 아니다.
