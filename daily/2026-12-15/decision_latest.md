# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-14T21:32:19+00:00`  ·  ET 세션: `2026-12-14`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
- 결정론적 · LLM 없음 · **주문 없음** · 멱등(같은 세션 날짜 재실행 = 동일 결과).
- 규칙: `docs/loop/decision_rules.md` (사전등록 2026-09-29). 기대치: `docs/loop/backtest_expectations.json`.

## 오늘의 판단

- **실계좌 추천 없음 — 기본 DCA 유지 (CANDIDATE 이상 전략 없음)**
  - 관찰 선두(추천 아님): `mom_top5_ndx` — 상태 EVALUATING
- **레버ETP 관찰 선두(추천 아님)**: `holy_grail` — 상태 EVALUATING

## 오늘 상태 변화

- (상태 변화 없음.)

### 실계좌 (16)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mom_top5_ndx` | EVALUATING | 55 | -1.38% | -6.28% | +14.23% | +55.13% | +17.45% | -5.40% | 0.62 | 0.13 |
| `ep_gap_swing` | EVALUATING | 55 | -4.38% | -18.86% | +11.15% | +52.04% | +13.14% | -7.15% | 0.92 | 0.16 |
| `ftlt_1x` | EVALUATING | 55 | -5.64% | -23.73% | +9.82% | +50.71% | +32.44% | -15.26% | 0.98 | 0.52 |
| `overnight_qqq` | EVALUATING | 55 | -10.38% | -39.81% | +4.74% | +45.64% | +23.73% | -11.95% | 1.64 | 0.15 |
| `qqq_bh` (벤치) | EVALUATING | 55 | -14.46% | -51.77% | +0.00% | +40.90% | +33.53% | -19.90% | 0.00 | 0.57 |
| `lrs200_qqq` | EVALUATING | 55 | -14.82% | -52.68% | -0.41% | +40.48% | +21.15% | -17.17% | -0.01 | 0.68 |
| `holygrail_hibeta` | EVALUATING | 55 | -27.02% | -77.01% | -15.88% | +25.01% | +49.33% | -35.27% | -1.47 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 5 | +0.00% | +0.00% | +2.80% | +8.98% | +0.00% | +0.00% | 0.59 | 0.00 |
| `lowvol_ndx` | WARMUP | 5 | -3.08% | -86.08% | -0.33% | +5.85% | +12.28% | -3.08% | -0.07 | 0.22 |
| `hi52_mom_ndx` | WARMUP | 5 | -3.86% | -91.63% | -1.14% | +5.04% | +13.70% | -3.86% | -0.48 | 0.22 |
| `resid_mom_ndx` | WARMUP | 5 | -4.19% | -93.26% | -1.49% | +4.70% | +27.26% | -4.19% | -0.77 | 0.14 |
| `buffer_hibeta` | DEMOTED | 55 | -30.43% | -81.60% | -20.65% | +20.24% | +44.66% | -34.58% | -1.76 | 0.94 |
| `simple_hibeta` | DEMOTED | 55 | -37.75% | -89.06% | -31.79% | +9.11% | +61.02% | -39.95% | -2.46 | 0.60 |
| `ftlt_hibeta` | DEMOTED | 55 | -40.26% | -90.96% | -35.89% | +5.00% | +55.93% | -42.37% | -2.87 | 0.82 |
| `ftlt_hibeta_psq` | DEMOTED | 55 | -40.26% | -90.97% | -35.90% | +4.99% | +59.68% | -44.26% | -2.49 | 0.89 |
| `hibeta_basket` | DEMOTED | 55 | -40.74% | -91.30% | -36.70% | +4.19% | +63.34% | -42.84% | -2.81 | 0.65 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 55 | +19.39% | +128.65% | +33.35% | +74.24% | +110.57% | -46.73% | 0.92 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 55 | +1.72% | +8.30% | +17.33% | +58.23% | +3.65% | +0.00% | 0.89 | 0.00 |
| `overnight_tqqq` | EVALUATING | 55 | -12.06% | -44.89% | +2.86% | +43.75% | +68.47% | -23.02% | 0.69 | 0.28 |
| `rsi2_tqqq` | EVALUATING | 55 | -14.77% | -52.57% | -0.36% | +40.54% | +56.50% | -23.88% | -0.02 | 0.99 |
| `voltarget_3x` | EVALUATING | 55 | -17.25% | -58.66% | -3.31% | +37.59% | +31.38% | -21.48% | -0.66 | 0.61 |
| `ftlt` | EVALUATING | 55 | -22.10% | -68.83% | -9.36% | +31.54% | +101.83% | -41.95% | -0.57 | 0.63 |
| `nine_sig` | EVALUATING | 55 | -26.88% | -76.79% | -15.68% | +25.22% | +52.37% | -32.80% | -1.05 | 0.45 |
| `ftlt_moc` | EVALUATING | 55 | -27.88% | -78.14% | -16.96% | +23.94% | +106.81% | -48.09% | -1.17 | 0.86 |
| `lrr_tqqq_sqqq` | EVALUATING | 55 | -30.31% | -81.46% | -20.49% | +20.41% | +102.03% | -47.37% | -0.60 | 0.72 |
| `lrr_tqqq` | EVALUATING | 55 | -32.68% | -84.23% | -23.95% | +16.94% | +63.45% | -40.11% | -1.63 | 0.81 |
| `sma200_buffer_tqqq` | EVALUATING | 55 | -32.68% | -84.23% | -23.95% | +16.94% | +63.45% | -40.11% | -1.61 | 0.85 |
| `lrs200_tqqq` | DEMOTED | 55 | -40.47% | -91.11% | -36.25% | +4.65% | +65.79% | -45.21% | -2.34 | 0.74 |
| `simple_rsi_uvxy` | DEMOTED | 55 | -43.17% | -92.85% | -40.90% | +0.00% | +98.35% | -51.10% | -2.08 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 55 | -43.17% | -92.85% | -40.90% | +0.00% | +98.35% | -51.10% | -2.06 | 0.63 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | EVALUATING | 55 | -30.47% | -81.66% | -20.72% | +20.18% | +52.33% | -32.22% | -1.00 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.868}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4867}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.812}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.3447}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.4558}
- `investigate_divergence` {"strategy": "simple_rsi_uvxy", "z": -2.0819}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (claude-opus-5-5)

- 상태: **채택(accepted)** · 모델 `claude-opus-5-5` · 시도 2회 · prompt_hash `0e6aba178afcbe4b`
- codex(gpt-6-astra) 실패 → Claude 폴백 · 사유: rc=1: chase more credits or try again at Dec 19th, 2026 1:44 PM.
ERROR: You’ve hit your usage limit. Visit https://chatgpt.com/settings/usage to purchase more credits or try again at Dec 19th, 2026 1:44 PM.
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.72
- 무엇이 바뀌었나: 직전 세션(2026-12-11) 이후 상태 전이는 없다. 추천 1순위도 그대로다(retail mom_top5_ndx, leverage holy_grail, 둘 다 EVALUATING). 미결 요청에 남은 12-11 z값과 비교하면 고베타 괴리는 대체로 줄었다. ftlt_hibeta는 -2.99에서 -2.87로, ftlt_hibeta_psq는 -2.67에서 -2.49로, lrs200_tqqq는 -2.44에서 -2.34로 움직였다. 반대로 hibeta_basket(-2.75→-2.81)과 simple_hibeta(-2.40→-2.46)는 조금 더 벌어졌다. simple_rsi_uvxy(z=-2.08)는 오늘 다시 괴리 요청 목록에 올랐다. buffer_hibeta(z=-1.76)는 -2 기준 위로 올라와 오늘 목록에서 빠졌다. overnight_qqq는 누적 -10.4%로 거의 같지만 z는 1.48에서 1.64로 올랐다. 이는 QQQ가 상대적으로 더 약했다는 뜻이다.
- 판단 근거: 실계좌(retail) 그룹에는 CANDIDATE나 LIVE_READY 전략이 하나도 없다. 그래서 추천 가능한 전략이 없고, 기본 DCA를 유지한다(sleeve_frac 0). 결정론적 1순위인 mom_top5_ndx도 상태는 EVALUATING이다. n=55 기준으로 누적 -1.38%, excess_qqq +14.2%, z=0.62다. 백테스트 기대(연 로그초과 +0.246, 추적변동성 0.306)에서 벗어난 폭은 노이즈 범위로 본다. 다만 승격 조건은 아직 충족하지 못했다. 같은 기간 QQQ 보유는 -14.5%였다. 따라서 retail 전략 대부분의 절대 손실은 시장 하락 레짐에서 온 몫이 크다. 고베타 묶음(ftlt_hibeta, ftlt_hibeta_psq, hibeta_basket, simple_hibeta)은 z가 -2.4~-2.9로 기대보다 계속 크게 부진하다. 이것은 고베타 노출이 하락장에서 증폭된 결과로 보이며, 수수료가 원인으로 보기는 어렵다. 이 전략들은 서로 상관이 높아 독립된 증거로 볼 수 없다. 따라서 결정론적 DEMOTED 판정을 그대로 둔다. overnight_qqq는 z=1.64로 양수다. 하지만 백테스트 기대 자체가 음수(연 -0.429)이고 절대수익도 -10.4%라서 추천 근거가 되지 않는다. 레버리지 그룹의 holy_grail(+19.4%)은 한국 리테일 제약 때문에 실계좌 대상이 아니다.
- 관찰 항목:
  - mom_top5_ndx: z=0.62, excess_qqq +14.2%. 승격 조건 충족 여부와 기대(연 +0.246) 대비 추이
  - 고베타 묶음(ftlt_hibeta, ftlt_hibeta_psq, hibeta_basket, simple_hibeta): z -2.4~-2.9 지속. 하락 레짐이 끝나도 회복하는지
  - buffer_hibeta: z -1.76으로 -2 기준 위로 회복. DEMOTED→EVALUATING 복귀 가능성
  - simple_rsi_uvxy와 tqqq_bh의 지표가 완전히 같음(cum -0.4317, excess_tqqq 0). 신호가 한 번도 바뀌지 않았거나 계산 경로를 공유하는 문제일 수 있음
  - lrr_tqqq와 sma200_buffer_tqqq의 cum·vol·mdd가 완전히 같음
  - WARMUP인 dualmom_trend_ndx는 n=5인데 cum 0, vol 0. 전량 현금 대기인지 미체결인지 확인 필요
  - overnight_qqq: 백테스트 기대는 음수인데 z는 양수. 구조적 개선으로 오해하지 말 것
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [medium] simple_rsi_uvxy — simple_rsi_uvxy의 cum·annual·vol·mdd가 tqqq_bh와 완전히 같고 excess_tqqq가 0이다. 백테스트대로라면 RSI/UVXY 전환 신호가 있어야 한다. 페이퍼 기간 동안 그 신호가 한 번도 발생하지 않았는지, 신호 계산이나 보유 경로를 tqqq_bh와 공유하는 결함인지 보유·신호 원장으로 확인한다. lrr_tqqq와 sma200_buffer_tqqq의 동일 지표도 같은 방식으로 함께 점검한다.
  - `investigate_divergence` [high] hibeta_basket — 고베타 묶음 조사를 2026-12-14 기준으로 병합 갱신한다(hibeta_basket z=-2.81, simple_hibeta -2.46, ftlt_hibeta -2.87, ftlt_hibeta_psq -2.49). 같은 기간 QQQ는 -14.5%였다. 고베타 노출이 하락장에서 증폭된 몫, 방어 신호 발생·집행의 차이, 비용과 잔차를 분해한다. 상관된 전략들은 독립 증거로 중복 계산하지 않는다.
  - `audit` [low] dualmom_trend_ndx — WARMUP 단계인 dualmom_trend_ndx가 n=5에서 cum 0, vol 0이다. 추세 필터 때문에 정상적으로 현금 대기 중인지, 신호 생성이나 체결이 누락됐는지 확인한다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
