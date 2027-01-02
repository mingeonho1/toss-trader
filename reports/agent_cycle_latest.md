# 에이전트 팀 사이클 요약: 2027-01-02 (토, weekly-sat, 신정 휴장 다음 날)

- 브랜치: `loop/2027-01-02`
- 결정 메모: `docs/loop/decisions/2027-01-02.md`
- 근거: paper-log `3c8c0a9`(2027-01-02 06:35:08 KST 발행). 01-01(금)은 신정 휴장이라 **ET 세션은 여전히 12-31(n=67)**이다. 휴장 재실행본이다.
  - 직전 발행 `83d6673`과 비교하면 `decisions.jsonl` 마지막 행이 `generated`를 빼고 md5 동일하다. `decision_state.json`도 `generated`만 바뀌었다. 상태 전이는 **0건**이다.
  - 기록 건전성(paper-analyst): 빠진 날 없음(12-20부터 연속), 캐시 폴백 없음. 기지 사안은 그대로 이어진다: U18(forward 장부에 휴장 행 추가, 판정 무관), U11(AES 유니버스 갱신 실패, 12-17 실행부터, 장부 영향 0), U19(intraday_collect 12-29~31 failed, 01-01은 휴장이라 skipped).
- 호출한 에이전트: paper-analyst, decider.
  - scout: 마지막 정찰이 12-31(2일 전)이라 부르지 않았다.
  - auditor: 새 사실이 없어 부르지 않았다. 휴장 재실행의 무해성은 12-26 감사에서 CONFIRMED됐다.
  - experimenter: M6 때문에 부르지 않았다.
  - risk-officer: 주문 경로·plist·허용목록 변경이 0건이라 부르지 않았다.
- 하지 않은 것: 주문, 자동화 설치·변경, `decision_rules.md` 수정, `.claude/agents/*` 수정, `src/`·`scripts/` 변경.
- python 실행: M6 때문에 **20사이클 연속** 막혔다. 이번에도 `verify.py --all` 승인이 거부됐다. CI(`test-and-verify`)로 대체한다.

## 1. 판단 변화: 없음 (근거: 페이퍼 세션 12-31, 비트 동일)

- **편성 변경 없음. 실계좌 추천 없음. 기본 DCA를 유지한다(슬리브 0%).** 01-01 메모의 D2(엔진 A-1 추천 문구 불채택)와 D3(U22 수정이 추천 선결조건)를 그대로 유지한다.
- CANDIDATE 5종(`mom_top5_ndx`·`ftlt_1x`·`ep_gap_swing`·`holy_grail`·`hot_rvol_swing`)은 1/5 그대로다. 카운터는 ET 거래일로 리플레이되므로 휴장일에는 올라가지 않는다.
- LLM 판사(`gpt-6-astra`): hold_dca, accepted, confidence 0.8. 변화가 없고 강등도 없다.

## 2. 요청 처리

- `requests.jsonl`에서 12-31 세션 LLM 요청 3행이 4행으로 덮어쓰기됐다. 의미상 새 요청은 **0건**이다.
  - audit[low] `dualmom_trend_ndx`(n=17, 현금 대기 확인): 01-01 판단("현금 대기 패턴, 새 감사 불필요")에 병합했다.
  - audit[high]에 추가된 비용 검증 문구: M6 대기 중인 `mom_top5_ndx` 감사와 비용 재계산 점검표에 병합했다.

## 3. 되돌려 보낸 횟수: 0

- PASS/CONDITIONAL 실험과 감사가 없었다.

## 4. 사용자 결정 필요

- **M6 (최우선, 20사이클)**: 루프에서 python 실행을 허용할지. 최소 범위는 `python -I experiments/*.py`, verify.py, pytest다. **시한은 약 01-15 세션(남은 ET 거래일 약 9세션)**이다. 넘기면 02-05에 LIVE_READY가 와도 "감사 미비"로 추천을 보류한다.
- **U22 (높음)**: `scripts/run_strategy.py` 결함 1(DCA 보유 전량 매도) 수정을 승인할지. 수정 전에는 실주문 모드로 절대 실행하지 말 것.
- U10(요청 dedup, 근거 1건 추가), U20(PSQ 주문 화면), U23, U24, U25, 슬리브 상한 초안(첫 추천 $500 권고).
- 이월 항목: U21, U19, U18, U11, U4(i), U17, U12.
- 실계좌 전환, `--execute`, 자동화 live 설치는 해당 사항이 없다.

## 5. 관전 포인트

- **01-04(월) 세션 → 01-05 06:35 KST 발행**: `nine_sig` 하한 판정(초과 −14.90%, 하한 −15%, 여유 0.097%p, 엔진 판정 그대로 수용), `overnight_tqqq` 3/5, 5종 CANDIDATE 2/5.
- 01-03·01-04 KST 발행본은 주말이라 새 세션이 없다. U18 휴장 행만 추가된다.
- **~01-15**: M6 시한. **02-05 세션**: 최단 LIVE_READY.
- 2027-01 초: SEC FY2027 요율, FINRA TAF, 토스 1월 공지(다음 정찰, 12-31로부터 7일 뒤인 01-07 이후).
