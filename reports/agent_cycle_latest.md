# 에이전트 팀 사이클 요약: 2026-12-10 (weekly-sat 인자, LLM 판사 게이트 킥으로 실행)

- 브랜치: `loop/2026-12-10`
- 결정 메모: `docs/loop/decisions/2026-12-10.md`
- 이번 사이클에서 하지 않은 것: 주문, 자동화 설치·변경, 실운영 체크아웃 수정, `decision_rules.md` 수정. 실계좌 전환은 사용자 승인 사항입니다.

## 1. 관측: 운영 장애가 최우선

### paper-log가 12-08 17:38 KST 이후 멈췄습니다

- 상황: 세션 12-08·12-09의 기록이 올라가지 않았습니다.
- 원인: 12-08 17시대에 관리자 권한으로 수동 실행을 했습니다. 이때 메인 체크아웃의 `data/_publish/.git` 소유자가 `BUILTIN/Administrators`로 바뀌었습니다.
- 결과: 그 뒤 일반 사용자 권한으로 도는 스케줄 작업(12-08 17:19, 12-09 06:25, 12-10 06:25)에서 `publish_records`가 실패했습니다. git이 `git add -A`를 `detected dubious ownership`(rc=128)으로 거부했습니다.
- 데이터: 스코어보드는 정상으로 돌았고(ok=11), 장부는 로컬에서 12-09 세션(n=52)까지 쌓였습니다. 잃은 데이터는 없습니다. 발행이 복구되면 밀린 분량이 한 번에 올라갑니다.

### LLM 판사가 여전히 unavailable입니다. 다만 원인이 바뀌었습니다

- 오류: `WinError 206`(파일 이름이나 확장명이 너무 깁니다).
- 바뀐 점: codex가 설치되어 이제 발견됩니다. 그래서 U14는 사실상 해소됐습니다.
- 남은 문제: 프롬프트를 명령줄 인자(argv)로 넘겨서 Windows 명령줄 길이 상한을 넘습니다.

## 2. 판단 변화 (근거: 로컬 `decision_latest`, 세션 12-09, n=52)

- **실계좌 추천은 없습니다. 기본 DCA를 유지합니다.** 편입 0, 퇴출 0, 상태 전이 0입니다.
- 관찰 선두가 `ep_gap_swing`에서 `mom_top5_ndx`로 바뀌었습니다.
  - `mom_top5_ndx`: 누적 +3.90%, vs QQQ +16.02%, z 0.79.
  - 첫 거래라 표본이 극히 작습니다. 추천이 아닙니다.
- WARMUP 신규 4종(n=2): `dualmom_trend_ndx`, `hi52_mom_ndx`, `lowvol_ndx`, `resid_mom_ndx`.
- DEMOTED 8개는 그대로입니다. 요청 6건은 hibeta 5종(G1)과 `lrs200_tqqq`(G2)의 재방출입니다.
- 감시 대상:
  - `rsi2_tqqq`: DD비 0.99.
  - `buffer_hibeta`: DD비 0.94.

## 3. 운영 수정 (이번 PR)

| 파일 | 수정 | 테스트 |
|---|---|---|
| `scripts/publish_records.py` | 발행 워크트리 경로 하나만 명령줄 `-c safe.directory=`로 신뢰합니다. 전역 설정과 허용목록은 바꾸지 않습니다. git이 실패하면 stderr를 예외 메시지에 싣습니다. | `tests/test_publish_records.py` 4개 |
| `scripts/loop/llm_judge.py` | codex 프롬프트를 stdin(`exec ... -`)으로 넘기고 `encoding=utf-8`을 씁니다. `--sandbox read-only`는 유지합니다. | `tests/test_llm_judge.py` +1 |

- risk-officer 판정은 **APPROVE**입니다. 주문 경로, 허용목록, 비밀정보 검사에는 영향이 없습니다.

## 4. 실험·정찰·감사

- 정찰: 생략했습니다. 마지막 intel이 12-08입니다.
- 실험·감사: 없습니다. PASS 또는 CONDITIONAL 판정이 하나도 없었습니다.
- R6-b 재시도 #3(12-10 예정): 실행하지 못했습니다. U12가 아직 미해결이고, 이 세션에서는 python을 실행할 수 없었습니다. 마감은 12-16이고 다음 사이클에서 판단합니다.

## 5. 되돌려 보낸 횟수: 0회

## 6. 통합 게이트

- 이 세션에서는 python 실행(pytest, `verify.py`)이 권한 승인 대기로 막혔습니다. 그래서 **로컬 게이트를 돌리지 못했습니다.**
- 대신 PR의 GitHub CI(pytest와 `verify --all`)로 판정합니다. CI가 초록일 때만 squash merge합니다.

## 7. 사용자 결정·조치 필요

- **U15 (즉시 복구, 권장)**: 관리자가 아닌 PowerShell에서 아래를 실행해 주세요.
  - `git config --global --add safe.directory C:/Users/mingh/github/toss-trader/data/_publish`
  - 더 확실하게 하려면 `data/_publish`와 `.git/worktrees/_publish`의 소유권을 mingh로 되돌려 주세요.
  - 폴더 ACL이 관리자 전용이면 코드 수정만으로는 복구되지 않습니다.
- **U16**: 앞으로 스코어보드나 발행을 수동으로 실행할 때 관리자 권한을 쓰지 말아 주세요.
- **M6**: 루프 세션에서 python(pytest, `verify.py`) 실행을 허용해 주세요. 허용 목록에 추가하는 방식입니다. 이게 없으면 로컬 게이트와 실험을 돌릴 수 없습니다.
- **M4 / M5 (다음 사이클)**:
  - M4: 발행이 실패하면 경보를 냅니다.
  - M5: 실제로는 unavailable인데 `llm_judge` 단계가 ok로 찍히는 문제를 고칩니다.
- U12(R6-b 마감 12-16), U8+F16, U13, U4(iii)는 아직 미결입니다.
