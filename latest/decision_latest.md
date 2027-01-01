# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2027-01-01T21:32:32+00:00`  ·  ET 세션: `2026-12-31`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
- 결정론적 · LLM 없음 · **주문 없음** · 멱등(같은 세션 날짜 재실행 = 동일 결과).
- 규칙: `docs/loop/decision_rules.md` (사전등록 2026-09-29). 기대치: `docs/loop/backtest_expectations.json`.

## 오늘의 판단

- **실계좌 추천**: `mom_top5_ndx` — 상태 **CANDIDATE** · 어제 대비: EVALUATING→CANDIDATE
  - 오늘의 dry-run 목표비중: `AMD`=20.0%, `CRWD`=20.0%, `MRVL`=20.0%, `MU`=20.0%, `TXN`=20.0%
- **레버ETP 관찰 선두(추천 아님)**: `holy_grail` — 상태 CANDIDATE
  - (참고) 오늘의 dry-run 목표비중: `TQQQ`=100.0%

## 오늘 상태 변화

| 전략 | 그룹 | 어제 | 오늘 | 사유 |
|---|---|---|---|---|
| `ep_gap_swing` | 실계좌 | EVALUATING | **CANDIDATE** | EVALUATING→CANDIDATE |
| `ftlt_1x` | 실계좌 | EVALUATING | **CANDIDATE** | EVALUATING→CANDIDATE |
| `holy_grail` | 레버ETP | EVALUATING | **CANDIDATE** | EVALUATING→CANDIDATE |
| `hot_rvol_swing` | 레버ETP | EVALUATING | **CANDIDATE** | EVALUATING→CANDIDATE |
| `mom_top5_ndx` | 실계좌 | EVALUATING | **CANDIDATE** | EVALUATING→CANDIDATE |

### 실계좌 (16)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mom_top5_ndx` | CANDIDATE | 67 | +6.24% | +25.99% | +16.94% | +49.80% | +26.47% | -7.23% | 0.66 | 0.18 |
| `ftlt_1x` | CANDIDATE | 67 | -4.29% | -15.41% | +6.50% | +39.37% | +30.39% | -15.26% | 0.58 | 0.52 |
| `ep_gap_swing` | CANDIDATE | 67 | -4.38% | -15.72% | +6.41% | +39.27% | +11.90% | -7.15% | 0.55 | 0.16 |
| `qqq_bh` (벤치) | EVALUATING | 67 | -10.32% | -34.01% | +0.00% | +32.86% | +32.41% | -19.90% | 0.00 | 0.57 |
| `overnight_qqq` | EVALUATING | 67 | -10.52% | -34.39% | -0.15% | +32.71% | +22.21% | -12.09% | 1.18 | 0.15 |
| `lrs200_qqq` | EVALUATING | 67 | -14.82% | -45.79% | -5.15% | +27.72% | +19.22% | -17.17% | -0.59 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 17 | +0.00% | +0.00% | -1.94% | -3.79% | +0.00% | +0.00% | -0.33 | 0.00 |
| `lowvol_ndx` | WARMUP | 17 | -2.66% | -34.56% | -4.63% | -6.48% | +13.41% | -4.14% | -0.76 | 0.30 |
| `resid_mom_ndx` | WARMUP | 17 | -3.01% | -38.17% | -4.99% | -6.84% | +23.92% | -5.46% | -1.40 | 0.18 |
| `hi52_mom_ndx` | WARMUP | 17 | -3.46% | -42.57% | -5.46% | -7.31% | +14.33% | -5.35% | -1.23 | 0.30 |
| `buffer_hibeta` | DEMOTED | 67 | -30.43% | -74.97% | -25.39% | +7.47% | +40.60% | -34.58% | -1.95 | 0.94 |
| `holygrail_hibeta` | DEMOTED | 67 | -32.31% | -77.47% | -28.14% | +4.72% | +45.37% | -35.27% | -2.19 | 0.68 |
| `simple_hibeta` | RETIRED | 67 | -33.16% | -78.53% | -29.40% | +3.46% | +60.21% | -40.31% | -2.13 | 0.61 |
| `hibeta_basket` | RETIRED | 67 | -35.82% | -81.61% | -33.47% | -0.60% | +62.16% | -42.84% | -2.40 | 0.65 |
| `ftlt_hibeta_psq` | RETIRED | 67 | -39.35% | -85.18% | -39.12% | -6.26% | +57.51% | -44.26% | -2.49 | 0.89 |
| `ftlt_hibeta` | RETIRED | 67 | -39.80% | -85.60% | -39.86% | -6.99% | +54.28% | -42.54% | -2.91 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | CANDIDATE | 67 | +12.58% | +57.22% | +22.74% | +55.60% | +101.15% | -46.73% | 0.42 | 0.72 |
| `hot_rvol_swing` | CANDIDATE | 67 | +3.29% | +13.15% | +14.12% | +46.99% | +6.48% | -1.61% | 0.64 | 0.03 |
| `overnight_tqqq` | EVALUATING | 67 | -9.20% | -30.62% | +1.31% | +34.18% | +64.26% | -23.02% | 0.64 | 0.28 |
| `rsi2_tqqq` | EVALUATING | 67 | -14.77% | -45.68% | -5.09% | +27.77% | +51.14% | -23.88% | -0.37 | 0.99 |
| `voltarget_3x` | EVALUATING | 67 | -15.29% | -46.92% | -5.70% | +27.16% | +29.19% | -21.48% | -0.98 | 0.61 |
| `ftlt` | EVALUATING | 67 | -19.13% | -55.54% | -10.34% | +22.52% | +95.08% | -41.95% | -0.60 | 0.63 |
| `nine_sig` | EVALUATING | 67 | -22.73% | -62.65% | -14.90% | +17.96% | +50.42% | -32.80% | -0.93 | 0.45 |
| `ftlt_moc` | DEMOTED | 67 | -28.49% | -72.10% | -22.55% | +10.32% | +98.23% | -48.09% | -1.35 | 0.86 |
| `lrr_tqqq` | DEMOTED | 67 | -32.68% | -77.93% | -28.69% | +4.18% | +57.57% | -40.11% | -1.77 | 0.81 |
| `sma200_buffer_tqqq` | DEMOTED | 67 | -32.68% | -77.93% | -28.69% | +4.18% | +57.57% | -40.11% | -1.75 | 0.85 |
| `simple_rsi_uvxy` | DEMOTED | 67 | -35.44% | -81.19% | -32.86% | +0.00% | +95.14% | -51.10% | -1.57 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 67 | -35.44% | -81.19% | -32.86% | +0.00% | +95.14% | -51.10% | -1.53 | 0.63 |
| `lrr_tqqq_sqqq` | DEMOTED | 67 | -41.58% | -87.16% | -42.86% | -10.00% | +98.65% | -50.55% | -1.15 | 0.77 |
| `lrs200_tqqq` | RETIRED | 67 | -40.47% | -86.20% | -40.98% | -8.12% | +59.80% | -45.21% | -2.42 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | DEMOTED | 67 | -30.47% | -75.03% | -25.45% | +7.41% | +47.52% | -32.22% | -1.12 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `audit` {"strategy": "btc_proxy_mstr_coin", "reason": "excess -25.5% < -15% at n=67≥63"}
- `audit` {"strategy": "buffer_hibeta", "reason": "excess -25.4% < -15% at n=67≥63"}
- `audit` {"strategy": "ftlt_hibeta", "reason": "excess -39.9% < -15% at n=67≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.9139}
- `audit` {"strategy": "ftlt_hibeta_psq", "reason": "excess -39.1% < -15% at n=67≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4867}
- `audit` {"strategy": "ftlt_moc", "reason": "excess -22.5% < -15% at n=67≥63"}
- `audit` {"strategy": "hibeta_basket", "reason": "excess -33.5% < -15% at n=67≥63"}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.4024}
- `audit` {"strategy": "holygrail_hibeta", "reason": "excess -28.1% < -15% at n=67≥63"}
- `investigate_divergence` {"strategy": "holygrail_hibeta", "z": -2.1908}
- `audit` {"strategy": "lrr_tqqq", "reason": "excess -28.7% < -15% at n=67≥63"}
- `audit` {"strategy": "lrr_tqqq_sqqq", "reason": "excess -42.9% < -15% at n=67≥63"}
- `audit` {"strategy": "lrs200_tqqq", "reason": "excess -41.0% < -15% at n=67≥63"}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.4154}
- `audit` {"strategy": "simple_hibeta", "reason": "excess -29.4% < -15% at n=67≥63"}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.1265}
- `audit` {"strategy": "simple_rsi_uvxy", "reason": "excess -32.9% < -15% at n=67≥63"}
- `audit` {"strategy": "sma200_buffer_tqqq", "reason": "excess -28.7% < -15% at n=67≥63"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `96115f7f441e29ab`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.8
- 무엇이 바뀌었나: 12-30 대비 ep_gap_swing, ftlt_1x, mom_top5_ndx가 EVALUATING에서 CANDIDATE로 전환됐다. mom_top5_ndx의 엔진 표시도 actionable=false에서 true로 바뀌고 목표 비중이 제공됐다. holy_grail과 hot_rvol_swing도 CANDIDATE로 전환됐지만 레버리지 그룹이므로 실계좌 추천에서 제외한다. 동시 승격의 구체적인 충족 조건은 번들에 없다. buffer_hibeta의 z는 -2.0368에서 -1.9534로 개선됐으나 DEMOTED를 유지한다. overnight_qqq는 전일 기록의 누적수익률 약 -10.19%에서 -10.52%로 손실이 확대됐지만 z는 1.1013에서 1.1845로 상승했다. 신규 후보들의 전일 상세 성과가 없어 승격을 당일 수익 개선으로 해석하지 않는다.
- 판단 근거: 추가 전략 배분은 보류한다. mom_top5_ndx는 실계좌 CANDIDATE 중 누적수익률 +6.24%, 최대낙폭 -7.23%, z=0.6592로 가장 유력하지만, n=67의 관측과 미결 손익·비용 감사만으로 실행 신뢰성을 확정하기 어렵다. 양의 z도 백테스트 기대를 구조적으로 개선했다는 증거는 아니다. ep_gap_swing은 백테스트 기대 연간 로그 초과수익이 음수이고, ftlt_1x는 해당 기대가 0.00602로 작아 비용 검증이 중요하다. 고베타 전략들의 지속적인 하방 괴리는 단기 노이즈만보다 불리한 공통 노출·레짐 민감도를 우선 조사할 사안이다. 다만 비용 원장과 노출별 손익이 없어 수수료·레짐의 기여를 확정할 수 없다. 결정론적 상태는 유지하며, confidence는 배분 보류 판단에 대한 신뢰도다.
- 관찰 항목:
  - mom_top5_ndx의 실제 투자 노출 기간·체결 수·종목별 손익과 목표 비중의 일치 여부를 확인한다. n=67을 독립적인 거래 67건으로 해석하지 않는다.
  - ep_gap_swing과 ftlt_1x의 누적수익률은 각각 -4.38%, -4.29%다. 상대성과 우위와 절대손실을 구분한다.
  - 고베타 전략들의 동행은 공통 노출일 수 있으므로 독립적인 레짐 증거로 중복 계산하지 않는다.
  - dualmom_trend_ndx는 n=17에도 누적수익률·변동성 0이다. 정상 현금 대기인지 확인하고 WARMUP을 유지한다.
  - 정찰 메모의 비용·규제 불확실성은 확정 변경으로 반영하지 않는다. 번들의 비용 조건을 적용하며, actionable 표시는 주문 승인이 아니다. 엔진은 실주문을 내지 않는다.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사에 병합한다. 12-30 전체 지표와 12-31 원천 가격·장부·n 산식, 지연 경보 해소 결과를 확보한다. 이번 동시 CANDIDATE 전환의 조건·규칙 버전을 검증하고 mom_top5_ndx의 신호·체결·손익 경로를 확인한다. 분배금과 가격 조정의 누락·중복 및 거래별 비용을 대조해 ≤$10 매수 무료, 매도 SEC/TAF 최소 $0.01, 주간 환전 0.05% 적용을 검증한다. 생성 시각 차이만으로 지연을 단정하지 않는다.
  - `investigate_divergence` [high] ftlt_hibeta — 기존 고베타 묶음 조사에 병합한다. z=-2.9139의 지속적인 하방 괴리와 ftlt_hibeta_psq·hibeta_basket·holygrail_hibeta의 소폭 z 개선, simple_hibeta의 소폭 악화를 공통 노출·방어 신호 집행·비용·잔차로 분해한다. 불리한 노출·레짐 민감도를 우선 가설로 검증하되 노이즈와 계산 오류를 배제하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=67, 누적수익률 -10.52%, z=1.1845로 병합 갱신한다. 절대손실 확대와 음의 백테스트 기대 대비 상방 괴리 확대를 구분한다. 기간·수익률 정의·체결 시각·비용·노출 조건을 맞춰 비교하며 노이즈를 우선 가설로 유지하고 비용과 시장 노출 기여를 분리한다.
  - `audit` [low] dualmom_trend_ndx — 기존 정상 대기 감사를 n=17로 병합 갱신한다. 누적수익률·변동성 0이 필터에 따른 현금 대기인지 신호·체결·가격 누락인지 원장으로 확인한다.
