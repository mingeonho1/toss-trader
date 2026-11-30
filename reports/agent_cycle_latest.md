# 에이전트 팀 사이클 요약 — 2026-12-01 (weekly-sat)

- 브랜치: `loop/2026-12-01` · 결정 메모: `docs/loop/decisions/2026-12-01.md`(D1~D6)
- **주문 없음 · 자동화 live 설치 없음 · 실운영 체크아웃 수정 없음.** 실계좌 전환은 사용자 승인 사항입니다.

## 1. 관측

- paper-log는 11-30 세션까지 n=45이고 누락된 세션은 없습니다. 11-26은 휴장, 11-28은 토요일이었습니다. 11-27 결과는 이틀 늦은 11-29에 생성됐습니다.
- 11-30에 `lrr_tqqq`와 `sma200_buffer_tqqq`가 DEMOTED로 바뀌었습니다(z −2.04/−2.02). 두 전략은 누적·변동성·MDD가 똑같았습니다. LLM 판사 판단은 hold_dca입니다.
- 실운영 체크아웃은 여전히 `upgrade/loop-engineering@92b7164`이고, U8은 아직 처리되지 않았습니다.

## 2. 판단 변화 (페이퍼 근거)

- **실계좌 추천 없음, 기본 DCA 유지.** 편입 0, 퇴출 0입니다.
- **lrr_tqqq와 sma200_buffer_tqqq는 EXPECTED_IDENTICAL입니다**(`reports/2026-12-01_lrr_sma200_identity.md`). 둘 다 09-29 매수, 11-06 매도로 체결이 같았습니다. 11-05 하루 동안 QQQ/SMA200 비율이 1.017에서 0.951로 떨어져 두 전략의 청산선을 같은 날 뚫었기 때문입니다. 손실의 51%가 11-05 갭 하루에서 나왔습니다. `simple_rsi_uvxy`와 `tqqq_bh`도 같은 경우입니다. 기간 중 RSI10 최대가 73.96으로 임계 79에 못 미쳐 신호가 한 번도 나지 않았습니다. 강등은 규칙대로 두되, 관측 1건으로 기록했습니다(D1).
- **R6 유니버스 절단은 CONFIRMED입니다**(`reports/2026-12-01_r6_universe.md`, experimenter 판정을 auditor가 확인).
  - 92b7164의 갱신 목록은 40개가 상한입니다. 그 결과 HIBETA는 46개 중 24개, NDX는 75개 중 21개만 신선했고, 나머지는 09-22부터 멈춰 있었습니다. 포워드 창 전체가 영향을 받았습니다.
  - **mom_top5_ndx의 45세션 0.00%는 실행 결함입니다.** 멈춘 INTC가 동결된 top5에 남아 있어 전 종목 체결이 막혔습니다. 배포 전에는 12월에도 같은 일이 반복됩니다. 해당 구간은 평가에서 제외했습니다(D2).
  - hibeta 6종은 "유니버스 결함 구간(24/46)"으로 표기했습니다(D3). 상태와 12-23 판정은 그대로 둡니다. 09-22 기준 바스켓 겹침이 9/10이라 이 표기를 성과 구제에 쓰지 않습니다.

## 3. 코드 수정 (이번 PR)

| 내용 | 파일 |
|---|---|
| hibeta 월 바스켓 정체 가드: 보유 종목이 QQQ보다 3세션 넘게 뒤처지면 그 달 안에서도 다시 선택합니다(엔진이 목표 전 종목의 당일가를 요구해 한 달 내내 미체결되는 문제 방지, R6 감사 후속 (a)). 회귀 테스트를 포함했습니다. | `src/toss_trader/paperlab_strategies/hibeta_basket.py`, `tests/test_paperlab_hibeta.py` |
| 진단 스크립트와 리포트 | `experiments/2026-12-01_r6_universe.py`, `experiments/audit_r6_universe.py`, `experiments/audit_lrr_sma200_identity.py`, `reports/2026-12-01_*` |

## 4. 되돌려 보낸 횟수·사유: 0회

- auditor의 두 판정이 모두 CONFIRMED/EXPECTED_IDENTICAL이라 재실험 요청은 없었습니다. auditor가 남긴 후속 (a)는 이번 사이클에 반영했고, (b)와 (c)는 미해결로 넘겼습니다.
- 정찰은 생략했습니다. 마지막 intel이 11-28이라 7일이 지나지 않았고, scout 요청도 없었습니다. 주문 경로 변경이 없어 risk-officer도 생략했습니다.

## 5. 통합 게이트

- `verify.py --changed`/`--all`: 차단 0건. `pytest -q`: 900 passed, 2 skipped.

## 6. 사용자 결정 필요

1. **U8 (최우선)**: `~/github/toss-trader`를 main으로 배포하고, 직후 `scripts/paperlab_run.py --refresh-universe-only`를 1회 실행해 주세요. 배포가 미뤄지면 12월 mom 장부도 무효가 되고, hibeta 절단과 hot_rvol 결함도 계속됩니다. 배포 후 첫 로그에서 `gap_full`이 약 76이고 `gap_full_failed`가 0인지 확인이 필요합니다.
2. **U4(iii)**: hibeta RETIRED 연기 여부를 12-16 전에 정해야 합니다. 권고는 "판정 연기"입니다.
3. **U9/U1/U3**: 모두 U8+F15 배포 후 첫 세션에 시작합니다.
4. **U10 (신규)**: 거래 이력이 같은 전략을 강등·승격 집계에서 1건으로 세는 부록입니다. 결과를 본 뒤에 나온 제안임을 명시했습니다.

## 7. 미해결 (`data/loop/requests.jsonl`)

- R6-b: 정체 22종목을 백필한 뒤 R3-b를 재생합니다(사전등록 기준: 겹침 ≥8/10, |Δz|<0.5, 12-16 전).
- R4-b, 배포 후 로그 점검, mom 무효 구간 종료일 확정(U8 배포일).
