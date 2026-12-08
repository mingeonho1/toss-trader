# 에이전트 팀 사이클 요약 — 2026-12-09 (weekly-sat)

- 브랜치: `loop/2026-12-09` · 결정 메모: `docs/loop/decisions/2026-12-09.md`
- **주문 없음 · 자동화 설치·변경 없음 · 실운영 체크아웃 수정 없음 · `decision_rules.md` 수정 없음.** 실계좌 전환은 사용자 승인 사항입니다.

## 1. 관측

- paper-log 최신 세션은 여전히 **12-07(n=50)**입니다. 12-08 `decision_latest`는 Windows로 옮긴 뒤(#19) 처음 수동으로 돌린 결과(17:36 KST)이고, 내용은 직전 사이클과 같습니다. 상태 전이 0건, CANDIDATE 0건, DEMOTED 8개 그대로입니다.
- 세션 12-08은 06:25 스케줄 직후라 아직 도착하지 않았습니다. 지연으로 보고 있고, 장부가 멈춘 것으로 판단하지 않았습니다. **07:00 KST 이후에도 없으면** 작업 스케줄러 실행 기록을 확인해야 합니다.
- 요청 5건(hibeta 4종은 G1, `lrs200_tqqq`는 G2)은 모두 재방출입니다. 새 요청은 없습니다. G3과 LLM 감사 병합 요청이 빠진 것은 LLM 판사가 동작하지 않았기 때문입니다.

## 2. 판단 변화 (페이퍼 근거)

- **실계좌 추천 없음, 기본 DCA 유지.** 편입 0, 퇴출 0입니다. 직전과 같은 세션이라 판단을 바꿀 근거가 없습니다.

## 3. 운영 수정 (신규 결함)

- **LLM 판사 unavailable** (`FileNotFoundError: [WinError 2]`, 12-08 Windows 첫 실행)
  - 원인 ①: 이 Windows PC의 PATH에 codex CLI가 없습니다. `codex`, `codex.cmd`, `codex.exe` 모두 찾지 못했습니다.
  - 원인 ②: 코드가 맥 Homebrew 경로를 고정해 두었고, `shell=False`로 확장자 없는 `codex`를 호출합니다. 그래서 npm shim(`.cmd`)을 찾지 못합니다.
  - 수정: `scripts/loop/llm_judge.py`에 `resolve_codex_bin()`을 추가했습니다.
    - `shutil.which`가 PATHEXT로 경로를 해석합니다.
    - 맥 경로는 Windows가 아닐 때만 씁니다.
    - codex가 없으면 "미설치/PATH 없음"이라는 오류를 명시적으로 냅니다.
    - Windows에서는 Homebrew PATH를 앞에 붙이지 않습니다.
    - `--sandbox read-only`는 유지했습니다.
  - 회귀 테스트 3개를 추가했습니다(`tests/test_llm_judge.py`). 해당 파일 24개가 통과했습니다(unittest).
  - **codex를 설치해야 실제로 복구됩니다(U14).**

## 4. 실험·정찰·준법·감사

- 정찰은 생략했습니다. 마지막 정찰(intel)이 12-08로 1일 전입니다.
- 실험·감사도 없습니다. PASS/CONDITIONAL 결과가 없었습니다.
- risk-officer도 생략했습니다. 주문 경로, 자동화, 허용목록에 변경이 없습니다.
- R6-b 재시도 #3은 일정대로 12-10에 실행합니다.

## 5. 되돌려 보낸 횟수·사유: 0회

## 6. 통합 게이트

- `verify.py --changed` 통과, `verify.py --all` 통과(차단 0건, 기존 F11 경고만).
- 전체 pytest는 **이 PC에서 돌릴 수 없었습니다.**
  - 루프 워크트리에 `.venv`가 없고, 시스템 Python에 pytest가 설치돼 있지 않습니다.
  - unittest로 대신 돌린 결과: 356개 중 38개는 `No module named pytest` 오류였습니다.
  - 실패 2개는 이번 변경과 관계없는 Windows 환경 문제입니다.
    - `test_agentloop_runner` 락 테스트: bash에서 git 저장소를 찾지 못했습니다.
    - `test_scoreboard` 날짜: 타임존이 하루 어긋났습니다.
- → 게이트는 **PR의 GitHub CI(ubuntu, `pytest -m "not network"` + `verify --all`)**로 판정합니다. CI가 초록일 때만 squash merge합니다(M3).

## 7. 사용자 결정 필요

- **U14 (신규)**: Windows에 codex CLI를 설치하고 로그인해 주세요(예: `npm i -g @openai/codex` → `codex login`). 그 전까지 LLM 판사는 매일 unavailable입니다. 결정론 판단은 그대로 유지됩니다.
- **U12 (기한 12-10, 내일)**: 루프가 토스 일봉을 받아올 경로를 정해 주세요. 정해지지 않으면 R6-b는 BLOCKED로 마감합니다.
- **M2**: `llm_judge`의 긴급 kick이 `launchctl` 기반이라 Windows에서 동작하지 않습니다. `schtasks`로 옮기려면 승인이 필요합니다.
- **M3**: 루프 워크트리용 Python 환경(.venv 링크 또는 pytest 설치)이 필요합니다.
- U8+F16, U13, U4(iii)(12-16 전)는 그대로 미결입니다.
