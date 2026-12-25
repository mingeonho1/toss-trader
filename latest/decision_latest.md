# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-25T21:32:32+00:00`  ·  ET 세션: `2026-12-24`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
- 결정론적 · LLM 없음 · **주문 없음** · 멱등(같은 세션 날짜 재실행 = 동일 결과).
- 규칙: `docs/loop/decision_rules.md` (사전등록 2026-09-29). 기대치: `docs/loop/backtest_expectations.json`.

## 오늘의 판단

- **실계좌 추천 없음 — 기본 DCA 유지 (CANDIDATE 이상 전략 없음)**
  - 관찰 선두(추천 아님): `mom_top5_ndx` — 상태 EVALUATING
- **레버ETP 관찰 선두(추천 아님)**: `holy_grail` — 상태 EVALUATING

## 오늘 상태 변화

| 전략 | 그룹 | 어제 | 오늘 | 사유 |
|---|---|---|---|---|
| `btc_proxy_mstr_coin` | 탐색 | EVALUATING | **DEMOTED** | excess -28.2% < -15% at n=63≥63 |
| `ftlt_moc` | 레버ETP | EVALUATING | **DEMOTED** | excess -16.8% < -15% at n=63≥63 |
| `lrr_tqqq` | 레버ETP | EVALUATING | **DEMOTED** | excess -31.4% < -15% at n=63≥63 |
| `lrr_tqqq_sqqq` | 레버ETP | EVALUATING | **DEMOTED** | excess -54.0% < -15% at n=63≥63 |
| `simple_rsi_uvxy` | 레버ETP | EVALUATING | **DEMOTED** | excess -27.1% < -15% at n=63≥63 |
| `sma200_buffer_tqqq` | 레버ETP | EVALUATING | **DEMOTED** | excess -31.4% < -15% at n=63≥63 |
| `tqqq_bh` | 레버ETP | EVALUATING | **DEMOTED** | excess -27.1% < -15% at n=63≥63 |

### 실계좌 (16)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mom_top5_ndx` | EVALUATING | 63 | +9.69% | +45.64% | +17.40% | +44.47% | +26.94% | -5.40% | 0.74 | 0.13 |
| `ftlt_1x` | EVALUATING | 63 | -1.63% | -6.45% | +6.50% | +33.58% | +31.23% | -15.26% | 0.60 | 0.52 |
| `ep_gap_swing` | EVALUATING | 63 | -4.38% | -16.64% | +3.67% | +30.74% | +12.27% | -7.15% | 0.38 | 0.16 |
| `qqq_bh` (벤치) | EVALUATING | 63 | -7.82% | -28.18% | +0.00% | +27.07% | +33.35% | -19.90% | 0.00 | 0.57 |
| `overnight_qqq` | EVALUATING | 63 | -9.00% | -31.61% | -1.20% | +25.87% | +22.85% | -11.95% | 1.03 | 0.15 |
| `lrs200_qqq` | EVALUATING | 63 | -14.82% | -47.89% | -7.89% | +19.18% | +19.81% | -17.17% | -0.97 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 13 | +0.00% | +0.00% | -4.68% | -12.32% | +0.00% | +0.00% | -0.75 | 0.00 |
| `resid_mom_ndx` | WARMUP | 13 | -0.55% | -10.93% | -5.23% | -12.87% | +26.82% | -5.46% | -1.63 | 0.18 |
| `lowvol_ndx` | WARMUP | 13 | -0.98% | -18.63% | -5.66% | -13.30% | +14.30% | -4.14% | -1.10 | 0.30 |
| `hi52_mom_ndx` | WARMUP | 13 | -1.94% | -33.75% | -6.64% | -14.28% | +15.73% | -5.35% | -1.69 | 0.30 |
| `holygrail_hibeta` | DEMOTED | 63 | -29.24% | -75.48% | -26.44% | +0.64% | +46.72% | -35.27% | -2.12 | 0.68 |
| `buffer_hibeta` | DEMOTED | 63 | -30.43% | -77.11% | -28.13% | -1.06% | +41.83% | -34.58% | -2.19 | 0.94 |
| `simple_hibeta` | RETIRED | 63 | -30.09% | -76.66% | -27.65% | -0.58% | +62.05% | -40.31% | -2.06 | 0.61 |
| `hibeta_basket` | RETIRED | 63 | -32.91% | -80.26% | -31.77% | -4.70% | +64.08% | -42.84% | -2.35 | 0.65 |
| `ftlt_hibeta_psq` | RETIRED | 63 | -36.60% | -84.31% | -37.42% | -10.34% | +59.28% | -44.26% | -2.45 | 0.89 |
| `ftlt_hibeta` | RETIRED | 63 | -37.06% | -84.77% | -38.15% | -11.08% | +55.95% | -42.54% | -2.87 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 63 | +22.61% | +129.00% | +28.53% | +55.60% | +103.85% | -46.73% | 0.66 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 63 | +3.29% | +14.05% | +11.38% | +38.45% | +6.69% | -1.61% | 0.52 | 0.03 |
| `overnight_tqqq` | EVALUATING | 63 | -5.64% | -20.77% | +2.42% | +29.49% | +66.09% | -23.02% | 0.69 | 0.28 |
| `ftlt` | EVALUATING | 63 | -11.92% | -40.30% | -4.55% | +22.53% | +97.75% | -41.95% | -0.40 | 0.63 |
| `voltarget_3x` | EVALUATING | 63 | -13.83% | -45.39% | -6.74% | +20.34% | +30.10% | -21.48% | -1.17 | 0.61 |
| `rsi2_tqqq` | EVALUATING | 63 | -14.77% | -47.77% | -7.84% | +19.24% | +52.75% | -23.88% | -0.60 | 0.99 |
| `nine_sig` | EVALUATING | 63 | -18.72% | -56.94% | -12.58% | +14.49% | +51.83% | -32.80% | -0.82 | 0.45 |
| `ftlt_moc` | DEMOTED | 63 | -22.12% | -63.65% | -16.75% | +10.32% | +101.06% | -48.09% | -1.16 | 0.86 |
| `simple_rsi_uvxy` | DEMOTED | 63 | -29.68% | -76.10% | -27.07% | +0.00% | +97.90% | -51.10% | -1.36 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 63 | -29.68% | -76.10% | -27.07% | +0.00% | +97.90% | -51.10% | -1.31 | 0.63 |
| `lrr_tqqq` | DEMOTED | 63 | -32.68% | -79.98% | -31.43% | -4.36% | +59.35% | -40.11% | -1.97 | 0.81 |
| `sma200_buffer_tqqq` | DEMOTED | 63 | -32.68% | -79.98% | -31.43% | -4.36% | +59.35% | -40.11% | -1.95 | 0.85 |
| `lrr_tqqq_sqqq` | DEMOTED | 63 | -46.26% | -91.99% | -53.96% | -26.89% | +101.00% | -50.55% | -1.50 | 0.77 |
| `lrs200_tqqq` | RETIRED | 63 | -40.47% | -87.86% | -43.73% | -16.65% | +61.61% | -45.21% | -2.63 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | DEMOTED | 63 | -30.47% | -77.17% | -28.20% | -1.12% | +48.97% | -32.22% | -1.32 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `audit` {"strategy": "btc_proxy_mstr_coin", "reason": "excess -28.2% < -15% at n=63≥63"}
- `audit` {"strategy": "buffer_hibeta", "reason": "excess -28.1% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.189}
- `audit` {"strategy": "ftlt_hibeta", "reason": "excess -38.2% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.8709}
- `audit` {"strategy": "ftlt_hibeta_psq", "reason": "excess -37.4% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4477}
- `audit` {"strategy": "ftlt_moc", "reason": "excess -16.8% < -15% at n=63≥63"}
- `audit` {"strategy": "hibeta_basket", "reason": "excess -31.8% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.3492}
- `audit` {"strategy": "holygrail_hibeta", "reason": "excess -26.4% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "holygrail_hibeta", "z": -2.1227}
- `audit` {"strategy": "lrr_tqqq", "reason": "excess -31.4% < -15% at n=63≥63"}
- `audit` {"strategy": "lrr_tqqq_sqqq", "reason": "excess -54.0% < -15% at n=63≥63"}
- `audit` {"strategy": "lrs200_tqqq", "reason": "excess -43.7% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.633}
- `audit` {"strategy": "simple_hibeta", "reason": "excess -27.7% < -15% at n=63≥63"}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.0624}
- `audit` {"strategy": "simple_rsi_uvxy", "reason": "excess -27.1% < -15% at n=63≥63"}
- `audit` {"strategy": "sma200_buffer_tqqq", "reason": "excess -31.4% < -15% at n=63≥63"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `c1f3075d79cad114`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.99
- 무엇이 바뀌었나: 12-23 대비 오늘은 n=63 및 초과성과 -15% 미만 조건으로 7개 전략이 새로 DEMOTED가 됐다. 이는 평가 표본 임계 도달에 따른 변화로, 오늘 하루 급락을 의미하지 않는다. retail 전략의 상태 변경은 없고 mom_top5_ndx의 EVALUATING 및 추천 불가 판단도 유지됐다. 전일 은퇴한 retail 전략 4개는 RETIRED를 유지한다. 전일 기록 대비 buffer_hibeta의 z는 -2.1655에서 -2.1890으로 악화했고, ftlt_hibeta는 -2.8797에서 -2.8709로 소폭 개선됐다. overnight_qqq는 누적손실이 약 -9.07%에서 -9.00%로 줄었지만 z는 1.0727에서 1.0337로 낮아져 절대손익 개선과 기대 대비 괴리 축소가 함께 나타났다. 전일 전체 지표가 없어 나머지 일간 성과 변화는 확정하지 않는다.
- 판단 근거: 추천 가능한 retail 전략 중 CANDIDATE 또는 LIVE_READY가 없어 전략 배분은 0으로 유지한다. mom_top5_ndx는 누적수익률 +9.69%, z=0.7352로 양호하지만 EVALUATING이므로 추천할 수 없다. 고베타 전략들의 지속적인 음의 z는 단기 노이즈만으로 설명하기보다 공통 노출·레짐 민감도를 우선 조사할 근거다. 다만 거래별 비용과 분배금 반영 원장이 없어 수수료 또는 레짐을 원인으로 확정할 수 없다. overnight_qqq의 양의 z도 음의 백테스트 기대 대비 상대적인 상방 괴리이며 수익성 개선의 확증은 아니다. 추가 강등을 정당화할 새로운 검증 결과는 없어 결정론적 상태를 유지한다. confidence는 추천 보류 판단에 대한 확신이다.
- 관찰 항목:
  - mom_top5_ndx: EVALUATING 유지 여부와 신호·체결·손익 경로 검증. 양의 누적성과만으로 승격하지 않는다.
  - buffer_hibeta·holygrail_hibeta: 지속적인 하방 괴리와 방어 신호 집행 여부. 상관된 전략의 동행을 독립 증거로 중복 계산하지 않는다.
  - dualmom_trend_ndx: n=13에서 누적수익률·변동성 0이 정상적인 현금 대기인지 확인한다.
  - 분배락과 조기 폐장 관련 메모는 원장 검증에 사용하되, 미확인 종목별 분배금·수수료 변경을 확정 사실로 반영하지 않는다.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사에 병합한다. 12-23 전체 지표와 12-24 원천 가격·장부·n 산식, 조기 폐장 시각 반영 및 기존 지연 경보 해소 결과를 확보한다. 생성 시각 차이만으로 지연을 단정하지 않는다. 분배락 시 가격 조정·미수 분배금·현금 반영의 누락 또는 중복을 점검한다. 거래별 비용 전후 손익으로 ≤$10 매수 무료, 매도 SEC/TAF 최소 $0.01, 주간 환전 0.05% 적용을 확인한다. mom_top5_ndx의 손익 경로와 dualmom_trend_ndx의 정상 대기 점검도 통합한다.
  - `audit` [medium]  — 기존 상태 전이 감사에 병합한다. 오늘 n=63 초과성과 조건의 적용 우선순위, 전일 은퇴 판정의 지속기간·규칙 버전, 강등 후 복귀 조건을 대조한다. buffer_hibeta의 과거 상태 왕복과 현재 DEMOTED 유지가 규칙에 부합하는지 확인하되 감사 전 임의로 상태를 변경하지 않는다.
  - `investigate_divergence` [high] ftlt_hibeta — 기존 고베타 묶음 조사를 z=-2.8709 기준으로 병합 갱신한다. buffer_hibeta·ftlt_hibeta_psq·hibeta_basket·holygrail_hibeta·simple_hibeta와 함께 공통 보유 노출, 방어 신호 발생·집행, 비용 및 잔차를 분해한다. 불리한 노출·레짐 민감도를 우선 가설로 검증하되 노이즈와 계산 오류를 배제하지 않고, 상관된 전략들을 독립 증거로 중복 계산하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=63, 누적수익률 -9.00%, z=1.0337로 병합 갱신한다. 전일 대비 절대손실 축소와 기대 대비 상방 괴리 축소를 구분한다. 백테스트와 기간·수익률 정의·체결 시각·비용·노출 조건을 맞춰 비교하고, 노이즈를 우선 가설로 유지하면서 비용과 시장 노출 기여를 분리한다.
