# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-18T21:32:49+00:00`  ·  ET 세션: `2026-12-18`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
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
| `mom_top5_ndx` | EVALUATING | 59 | +14.51% | +80.19% | +22.15% | +49.91% | +26.12% | -5.40% | 1.11 | 0.13 |
| `ftlt_1x` | EVALUATING | 59 | -2.07% | -8.70% | +6.50% | +34.27% | +32.06% | -15.26% | 0.62 | 0.52 |
| `ep_gap_swing` | EVALUATING | 59 | -4.38% | -17.68% | +4.12% | +31.88% | +12.68% | -7.15% | 0.41 | 0.16 |
| `overnight_qqq` | EVALUATING | 59 | -7.62% | -28.89% | +0.75% | +28.51% | +23.47% | -11.95% | 1.21 | 0.15 |
| `qqq_bh` (벤치) | EVALUATING | 59 | -8.24% | -31.18% | +0.00% | +27.76% | +34.25% | -19.90% | 0.00 | 0.57 |
| `lrs200_qqq` | EVALUATING | 59 | -14.82% | -50.18% | -7.44% | +20.33% | +20.45% | -17.17% | -0.94 | 0.68 |
| `holygrail_hibeta` | EVALUATING | 59 | -27.60% | -75.42% | -23.70% | +4.07% | +47.63% | -35.27% | -1.98 | 0.68 |
| `resid_mom_ndx` | WARMUP | 9 | +0.08% | +2.56% | -4.15% | -11.10% | +31.83% | -5.46% | -1.53 | 0.18 |
| `dualmom_trend_ndx` | WARMUP | 9 | +0.00% | +0.00% | -4.23% | -11.18% | +0.00% | +0.00% | -0.79 | 0.00 |
| `lowvol_ndx` | WARMUP | 9 | -2.30% | -52.00% | -6.56% | -13.51% | +14.77% | -4.14% | -1.56 | 0.30 |
| `hi52_mom_ndx` | WARMUP | 9 | -3.33% | -65.62% | -7.62% | -14.57% | +17.25% | -5.35% | -2.32 | 0.30 |
| `simple_hibeta` | DEMOTED | 59 | -28.28% | -76.40% | -24.64% | +3.13% | +63.60% | -40.31% | -1.91 | 0.61 |
| `buffer_hibeta` | DEMOTED | 59 | -30.43% | -79.32% | -27.68% | +0.08% | +43.18% | -34.58% | -2.21 | 0.94 |
| `hibeta_basket` | DEMOTED | 59 | -31.34% | -80.48% | -29.00% | -1.24% | +65.74% | -42.84% | -2.22 | 0.65 |
| `ftlt_hibeta_psq` | DEMOTED | 59 | -35.13% | -84.75% | -34.68% | -6.92% | +60.76% | -44.26% | -2.35 | 0.89 |
| `ftlt_hibeta` | DEMOTED | 59 | -35.61% | -85.23% | -35.41% | -7.65% | +57.28% | -42.54% | -2.76 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 59 | +21.22% | +130.72% | +27.84% | +55.60% | +106.80% | -46.73% | 0.67 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 59 | +2.72% | +12.37% | +11.28% | +39.05% | +6.83% | -1.61% | 0.54 | 0.03 |
| `overnight_tqqq` | EVALUATING | 59 | -2.69% | -10.86% | +5.95% | +33.71% | +67.79% | -23.02% | 0.90 | 0.28 |
| `ftlt` | EVALUATING | 59 | -12.92% | -45.18% | -5.24% | +22.53% | +100.43% | -41.95% | -0.42 | 0.63 |
| `voltarget_3x` | EVALUATING | 59 | -14.03% | -48.15% | -6.52% | +21.24% | +31.01% | -21.48% | -1.16 | 0.61 |
| `rsi2_tqqq` | EVALUATING | 59 | -14.77% | -50.06% | -7.38% | +20.38% | +54.53% | -23.88% | -0.58 | 0.99 |
| `nine_sig` | EVALUATING | 59 | -19.17% | -60.34% | -12.68% | +15.08% | +53.21% | -32.80% | -0.85 | 0.45 |
| `ftlt_moc` | EVALUATING | 59 | -23.00% | -67.74% | -17.44% | +10.32% | +103.85% | -48.09% | -1.18 | 0.86 |
| `lrr_tqqq` | EVALUATING | 59 | -32.68% | -82.08% | -30.97% | -3.21% | +61.30% | -40.11% | -1.99 | 0.81 |
| `sma200_buffer_tqqq` | EVALUATING | 59 | -32.68% | -82.08% | -30.97% | -3.21% | +61.30% | -40.11% | -1.98 | 0.85 |
| `lrr_tqqq_sqqq` | EVALUATING | 59 | -44.33% | -92.15% | -49.98% | -22.21% | +103.52% | -48.77% | -1.44 | 0.75 |
| `simple_rsi_uvxy` | DEMOTED | 59 | -30.48% | -79.40% | -27.76% | +0.00% | +100.55% | -51.10% | -1.42 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 59 | -30.48% | -79.40% | -27.76% | +0.00% | +100.55% | -51.10% | -1.38 | 0.63 |
| `lrs200_tqqq` | DEMOTED | 59 | -40.47% | -89.50% | -43.27% | -15.51% | +63.60% | -45.21% | -2.68 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | EVALUATING | 59 | -30.47% | -79.38% | -27.74% | +0.02% | +50.57% | -32.22% | -1.35 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.2136}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.7562}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.347}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.2231}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.6825}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (claude-opus-5-5)

- 상태: **채택(accepted)** · 모델 `claude-opus-5-5` · 시도 2회 · prompt_hash `1b95b9c120a079f9`
- codex(gpt-6-astra) 실패 → Claude 폴백 · 사유: rc=1: chase more credits or try again at Dec 22nd, 2026 8:45 AM.
ERROR: You’ve hit your usage limit. Visit https://chatgpt.com/settings/usage to purchase more credits or try again at Dec 22nd, 2026 8:45 AM.
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.8
- 무엇이 바뀌었나: 오늘 상태 전이는 없다. 하지만 하방 괴리 전략의 z가 전일보다 일제히 나빠졌다: buffer_hibeta -2.12→-2.21, ftlt_hibeta -2.63→-2.76, ftlt_hibeta_psq -2.24→-2.35, hibeta_basket -2.14→-2.22, lrs200_tqqq -2.61→-2.68. 전일 QQQ +4.32% 급등으로 생긴 괴리 축소분이 일부 되돌려진 것이다. simple_hibeta(z -1.91)는 오늘 자동 괴리 요청에서 빠졌지만 DEMOTED 상태는 그대로다. holygrail_hibeta는 z -1.98로 강등 임계 -2.0 바로 위에 있다. 신규 WARMUP 전략 중 hi52_mom_ndx(n=9, z -2.32)와 lowvol_ndx(z -1.56)는 초기 약세지만 표본이 너무 작다. 실계좌 추천 후보 표시는 mom_top5_ndx로 바뀌지 않았다.
- 판단 근거: 결정론적 상태에서 실계좌(retail) 그룹에 CANDIDATE나 LIVE_READY인 전략이 하나도 없다. 그래서 추천은 규칙상 불가능하고 hold_dca를 유지한다. retail 표시 선두인 mom_top5_ndx(n=59, 누적 +14.5%, excess_qqq +22.2%, z 1.11, MDD -5.4%)는 백테스트 기대(연 로그 초과 +0.246, 추적변동성 0.306)와 방향이 같다. 다만 여전히 EVALUATING 상태이고 표본이 59세션뿐이어서 승격 판단은 상태기계에 맡긴다. 고베타 묶음(buffer_hibeta, ftlt_hibeta, ftlt_hibeta_psq, hibeta_basket, simple_hibeta, holygrail_hibeta)은 같은 기간 QQQ(누적 -8.2%)보다 약 25~35%p 뒤처져 있다. 이 전략들은 공통 노출로 함께 움직이므로 하나의 증거로 봐야 한다. 백테스트 MDD에 가까운 낙폭(dd_ratio 0.65~0.94)이 고변동 하락장에서 나타났다는 점을 보면, 수수료보다는 레짐·노출 쪽 하방 괴리로 보는 편이 맞다. 다만 기존 감사들이 체결과 산식이 정합한다고 확인했으므로 계산 오류 가능성은 낮다. overnight_qqq의 상방 괴리(z 1.21)는 음의 백테스트 기대와 반대 방향이지만 노이즈로 보는 시각을 유지한다. 레버리지 그룹 holy_grail(+21.2%)은 실계좌 대상이 아니라서 참고만 한다.
- 관찰 항목:
  - holygrail_hibeta z -1.98: 다음 세션에 -2.0을 밑돌면 자동 강등 예상
  - buffer_hibeta: 재강등 뒤 z -2.21로 악화했다. 복귀/강등 히스테리시스 감사(저우선)의 결과를 기다리는 중
  - mom_top5_ndx: retail 선두 유지 여부와 CANDIDATE 승격 조건 충족 시점
  - hi52_mom_ndx: WARMUP n=9인데 z -2.32라는 초기 약세. 표본 누적 뒤 재평가
  - overnight_qqq: 음의 백테스트 기대 대비 상방 괴리(z 1.21)가 지속되는지
  - 최근 ±3% 급변일이 반복되는 고변동 구간에서 고베타 묶음의 민감도
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `investigate_divergence` [medium] hibeta_basket — 기존 고베타 묶음 조사에 병합한다. 12-18 기준 buffer_hibeta z -2.21, ftlt_hibeta z -2.76, ftlt_hibeta_psq z -2.35, hibeta_basket z -2.22로 전일 급등일의 괴리 축소가 일부 되돌려졌다. 하락일과 반등일의 비대칭 민감도(하락 증폭 대비 반등 포착)를 노출, 방어 신호, 비용, 잔차로 분해한다. 상관된 전략을 독립 증거로 중복 계산하지 않는다.
  - `audit` [low] holygrail_hibeta — z -1.98로 강등 임계 바로 위에 있다. 다른 고베타 전략과 공통 노출인지 확인하고, 임계 근처에서 상태가 왕복하지 않도록 기존 buffer_hibeta 히스테리시스 감사와 묶어 점검한다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
