# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-19T21:32:31+00:00`  ·  ET 세션: `2026-12-18`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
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

- 상태: **채택(accepted)** · 모델 `claude-opus-5-5` · 시도 2회 · prompt_hash `633123df3dff1324`
- codex(gpt-6-astra) 실패 → Claude 폴백 · 사유: rc=1: chase more credits or try again at Dec 22nd, 2026 8:45 AM.
ERROR: You’ve hit your usage limit. Visit https://chatgpt.com/settings/usage to purchase more credits or try again at Dec 22nd, 2026 8:45 AM.
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.8
- 무엇이 바뀌었나: 오늘(2026-12-18 세션)은 결정론적 상태 전이가 없습니다. 추천 선두도 retail mom_top5_ndx, leverage holy_grail로 어제와 같으며 둘 다 실행 불가(EVALUATING)입니다. buffer_hibeta는 전일 재강등 이후 z가 -2.12에서 -2.21로 소폭 악화돼 DEMOTED를 유지합니다. ftlt_hibeta(z -2.63→-2.76)와 hibeta_basket(-2.14→-2.22)도 12-17 급등일에 줄었던 괴리가 다시 소폭 벌어졌습니다. 편성 변경 근거는 없습니다.
- 판단 근거: 실계좌(retail) 그룹에는 CANDIDATE나 LIVE_READY 상태인 전략이 하나도 없습니다. 그래서 규칙상 추천할 수 없고 hold_dca를 유지합니다. 결정론적 선두는 mom_top5_ndx입니다(EVALUATING, n=59, 누적 +14.5%, excess_qqq +22.2%, z=1.11, mdd -5.4%). 백테스트 기대(연 로그 초과수익 +24.6%)보다 위쪽으로 벗어나 있지만, 59세션 표본에서 z≈1.1은 노이즈 범위입니다. 승격 근거로 쓰지 않습니다. 고베타 묶음(buffer_hibeta, ftlt_hibeta, ftlt_hibeta_psq, hibeta_basket, simple_hibeta)은 모두 DEMOTED이고 z는 -1.9~-2.8입니다. 같은 기간 QQQ 누적 -8.2%, 최근 ±3% 급변일 반복을 보면, 하락·고변동 구간에서 고베타 노출이 증폭된 레짐 요인이 주 원인으로 보입니다. 다만 이 전략들은 서로 상관돼 있어 독립 증거로 중복 계산하지 않습니다. 비용 요인은 작다고 봅니다. 정찰 결과 수수료·환전 가정에 변경이 없고 TAF는 최소 $0.01 수준입니다. holygrail_hibeta(EVALUATING, z=-1.98)는 강등 임계 -2.0에 바짝 붙어 있습니다. 하지만 결정론 규칙이 아직 강등하지 않았고 같은 묶음과 상관도 높아 추가 강등 오버라이드는 하지 않고 감시만 합니다. WARMUP 신규 4종(dualmom_trend_ndx, hi52_mom_ndx, lowvol_ndx, resid_mom_ndx)은 n=9라 판단할 수 없습니다.
- 관찰 항목:
  - holygrail_hibeta z=-1.98: 강등 임계 -2.0 근접, 다음 세션 결정론적 강등 가능성
  - mom_top5_ndx: 상방 괴리(z 1.11) 지속 여부와 CANDIDATE 승격 조건 충족 시점
  - buffer_hibeta: DEMOTED↔EVALUATING 왕복 재발 여부(히스테리시스 감사 미결)
  - WARMUP 4종(dualmom_trend_ndx cum 0·vol 0 현금 대기 정상 여부 포함) n 누적 추이
  - 2027-01-01 FINRA TAF 재개 시 소액 매도 비용 가정 복귀 확인
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `investigate_divergence` [medium] holygrail_hibeta — z=-1.98로 강등 임계에 근접했다. 기존 고베타 묶음 조사에 병합하고, 방어 신호 발생·집행이 다른 고베타 전략과 어떻게 다른지 비용 전후 손익으로 분해한다. 상관된 전략은 독립 증거로 중복 계산하지 않는다.
