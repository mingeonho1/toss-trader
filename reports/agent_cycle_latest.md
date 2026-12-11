# 에이전트 팀 사이클 요약: 2026-12-12 (weekly-sat, 토요일 정기)

- 브랜치: `loop/2026-12-12`
- 결정 메모: `docs/loop/decisions/2026-12-12.md`
- 감사 리포트: `reports/audits/2026-12-12_hibeta_divergence_and_mom_fix.md`
- 정찰: `docs/pipeline/intel/2026-12-12.md`
- 하지 않은 것: 주문, 자동화 설치·변경, 실운영 체크아웃 수정, `decision_rules.md` 수정. 실계좌 전환은 사용자 승인 사항입니다.

## 1. 판단 변화 (근거: 세션 12-11, n=54, 메인 로컬 `reports/decision_latest.md` — paper-log 발행 전)

- **실계좌 추천은 없습니다. 기본 DCA를 유지합니다.** 상태 변화 0, 편입 0, 퇴출 0입니다.
- LLM 판사(`gpt-6-astra`)는 12-11에 **unavailable**(사용량 한도)이었습니다. 결정론 결과만으로 결론은 같습니다.
- `mom_top5_ndx` 누적 −1.71% → +1.53%는 12-08 진입분(구 바스켓)의 가격 상승입니다. 성과로 보지 않습니다. PR #31 수정 후 12-11에 12월 바스켓이 MU·AMD·MRVL·CRWD·TXN으로 재선정됐고(정체 후보 없음), 교정 거래는 12-14 종가입니다. eval_start는 12-14로 정합니다.
- `hot_rvol_swing`은 54세션 무거래였다가 12-11에 첫 신호(SHOP)가 났습니다. 그 전의 vs QQQ +14.28%p는 현금 효과입니다.
- 기록 건전성: 빠진 세션이 없습니다. 값이 그대로인 전략(ep_gap_swing·buffer_hibeta·holygrail_hibeta)은 장부 정지가 아니라 현금 보유입니다.

## 2. 감사 결과

| 감사 | 판정 | 요지 |
|---|---|---|
| A. `mom_top5_ndx` 캐시 수정 사후 검증 | CONFIRMED | 재선정이 정상입니다. 교정 거래 예상 비용은 unit 약 $0.85, real 약 $0.06입니다. |
| B. 고베타 6종 하방 괴리 | WEAKENED | 괴리는 실재하지만 증거는 사실상 **1건**입니다(09-29~11-04 공통 바스켓 노출). psq의 z는 실제보다 나쁘고 simple의 z는 실제보다 좋게 나온 원장 아티팩트입니다. z 분모(TE 0.31 vs 실현 약 0.4)도 영향을 줍니다. |
| 신규 결함 | 발견 | `hibeta_basket`의 12월 바스켓도 DELL·ANET 정체 가격으로 뽑혔습니다. `_ndx_factor`도 같은 구조에 노출돼 있습니다. |

## 3. 이번 PR의 수정 (재실험 요청 1번)

| 파일 | 수정 |
|---|---|
| `src/toss_trader/paperlab_strategies/hibeta_basket.py` | `monthly_basket`(hibeta_basket과 신호형 5종 공용)에 PR #31 규약을 이식했습니다. 선정 때 3세션 넘게 멈춘 후보를 `{m_key}_stale`에 기록합니다. 그 후보가 같은 달 안에 신선해지면 재선정합니다. `{m_key}_asof`가 없는 구버전 상태는 한 번 다시 계산합니다. 파라미터는 바꾸지 않았습니다. |
| `src/toss_trader/paperlab_strategies/_ndx_factor.py` | NDX 팩터 4종의 골격에 같은 규약(`selected_asof`·`stale_at_select`)을 넣었습니다. |
| `tests/test_paperlab_late_bars.py` | 테스트 4개를 추가했습니다. 갭필 시 재선정, 계속 멈춘 심볼은 캐시 유지, 구버전 상태 1회 재계산, NDX 팩터를 검사합니다. |

- risk-officer는 **APPROVE**했습니다. 주문 경로·자동화·허용목록 무관, 파라미터 불변, 장부를 다시 쓰지 않음, 매일 재선정 위험 없음을 확인했습니다.
- 머지되면 다음 06:25 실행에서 hibeta 계열과 NDX 팩터 4종이 한 번 재선정됩니다. 예상은 hibeta_basket에서 NVDA·ORCL이 빠지고 DELL·ANET이 들어가는 것입니다. 이 거래는 **결함 교정이고 성과가 아닙니다.**

## 4. 되돌려 보낸 횟수: 0회

- PASS/CONDITIONAL 실험이 없어서 반박 루프가 돌지 않았습니다.
- 정찰 결과 비용·규제 변경이 없고 새 카드도 0장이라 experimenter가 할 일이 없었습니다.

## 5. 통합 게이트

- 이번 세션에서도 python 실행(pytest, `verify.py`)이 권한 승인 대기로 막혔습니다(M6). **로컬 게이트는 돌리지 못했습니다.**
- PR의 GitHub CI(pytest + `verify --all`)로 판정합니다. CI가 초록일 때만 squash merge하고, 실패하면 PR을 열어 둔 채 다음 사이클로 넘깁니다.

## 6. 미해결 (다음 사이클로 넘김)

- 재실험 요청 2번: hibeta 6종의 깨끗한 z를 재생으로 구합니다. python이 필요합니다.
- 재실험 요청 3번: `eval_start` 표기, 그리고 hibeta 상관 그룹 요청을 하나로 묶습니다.
- 재실험 요청 4번: 12-15 사이클에서 `mom_top5_ndx` 교정 체결과 SHOP 체결을 점검합니다.
- 재실험 요청 5번(저우선): 소액 미세매도 비용 변형을 봅니다.
- M5 구현: `llm_judge`가 unavailable일 때 상태를 정확히 표시합니다.
- R6-b: 12-15까지 U12와 M6이 풀리지 않으면 12-16에 BLOCKED로 마감합니다.

## 7. 사용자 결정·조치 필요

- **U12**: 토스 일봉 경로를 승인해 주세요. 마감은 12-15 사이클입니다.
- **M6**: 루프 세션에서 python 실행을 허용해 주세요. 세 사이클 연속으로 막혔고, 로컬 게이트·재생 실험·R6-b가 모두 이것 때문에 멈춰 있습니다.
- **M7 (신규)**: LLM 판사 사용량 한도. 권고는 unavailable을 허용하고 표시만 정확히 하는 것입니다(M5).
