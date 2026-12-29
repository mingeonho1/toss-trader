# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-29T21:32:49+00:00`  ·  ET 세션: `2026-12-29`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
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
| `mom_top5_ndx` | EVALUATING | 65 | +8.25% | +36.64% | +16.98% | +45.94% | +26.68% | -5.47% | 0.68 | 0.14 |
| `ftlt_1x` | EVALUATING | 65 | -2.52% | -9.56% | +6.50% | +35.46% | +30.77% | -15.26% | 0.59 | 0.52 |
| `ep_gap_swing` | EVALUATING | 65 | -4.38% | -16.16% | +4.58% | +33.53% | +12.08% | -7.15% | 0.44 | 0.16 |
| `qqq_bh` (벤치) | EVALUATING | 65 | -8.66% | -30.00% | +0.00% | +28.95% | +32.84% | -19.90% | 0.00 | 0.57 |
| `overnight_qqq` | EVALUATING | 65 | -10.25% | -34.47% | -1.68% | +27.27% | +22.55% | -11.95% | 1.00 | 0.15 |
| `lrs200_qqq` | EVALUATING | 65 | -14.82% | -46.82% | -6.98% | +21.97% | +19.51% | -17.17% | -0.84 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 15 | +0.00% | +0.00% | -3.77% | -9.53% | +0.00% | +0.00% | -0.59 | 0.00 |
| `lowvol_ndx` | WARMUP | 15 | -0.71% | -12.08% | -4.49% | -10.25% | +13.30% | -4.14% | -0.79 | 0.30 |
| `resid_mom_ndx` | WARMUP | 15 | -0.88% | -14.71% | -4.65% | -10.41% | +24.92% | -5.46% | -1.38 | 0.18 |
| `hi52_mom_ndx` | WARMUP | 15 | -1.81% | -27.99% | -5.60% | -11.35% | +14.76% | -5.35% | -1.33 | 0.30 |
| `buffer_hibeta` | DEMOTED | 65 | -30.43% | -76.03% | -27.22% | +1.73% | +41.20% | -34.58% | -2.10 | 0.94 |
| `holygrail_hibeta` | DEMOTED | 65 | -30.71% | -76.42% | -27.63% | +1.32% | +46.04% | -35.27% | -2.18 | 0.68 |
| `simple_hibeta` | RETIRED | 65 | -31.50% | -77.46% | -28.78% | +0.17% | +61.11% | -40.31% | -2.11 | 0.61 |
| `hibeta_basket` | RETIRED | 65 | -34.29% | -80.86% | -32.93% | -3.98% | +63.11% | -42.84% | -2.40 | 0.65 |
| `ftlt_hibeta_psq` | RETIRED | 65 | -37.92% | -84.70% | -38.62% | -9.67% | +58.39% | -44.26% | -2.49 | 0.89 |
| `ftlt_hibeta` | RETIRED | 65 | -38.37% | -85.13% | -39.35% | -10.40% | +55.11% | -42.54% | -2.92 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 65 | +19.24% | +99.94% | +26.65% | +55.60% | +102.33% | -46.73% | 0.57 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 65 | +3.29% | +13.58% | +12.29% | +41.24% | +6.58% | -1.61% | 0.56 | 0.03 |
| `overnight_tqqq` | EVALUATING | 65 | -8.89% | -30.47% | -0.17% | +28.78% | +65.23% | -23.02% | 0.54 | 0.28 |
| `voltarget_3x` | EVALUATING | 65 | -14.32% | -45.58% | -6.40% | +22.56% | +29.63% | -21.48% | -1.10 | 0.61 |
| `ftlt` | EVALUATING | 65 | -14.34% | -45.65% | -6.43% | +22.53% | +96.27% | -41.95% | -0.46 | 0.63 |
| `rsi2_tqqq` | EVALUATING | 65 | -14.77% | -46.70% | -6.93% | +22.03% | +51.93% | -23.88% | -0.52 | 0.99 |
| `nine_sig` | EVALUATING | 65 | -20.01% | -58.48% | -13.26% | +15.69% | +51.04% | -32.80% | -0.85 | 0.45 |
| `ftlt_moc` | DEMOTED | 65 | -24.26% | -66.39% | -18.63% | +10.32% | +99.51% | -48.09% | -1.22 | 0.86 |
| `simple_rsi_uvxy` | DEMOTED | 65 | -31.62% | -77.61% | -28.95% | +0.00% | +96.40% | -51.10% | -1.42 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 65 | -31.62% | -77.61% | -28.95% | +0.00% | +96.40% | -51.10% | -1.38 | 0.63 |
| `lrr_tqqq` | DEMOTED | 65 | -32.68% | -78.95% | -30.52% | -1.57% | +58.44% | -40.11% | -1.89 | 0.81 |
| `sma200_buffer_tqqq` | DEMOTED | 65 | -32.68% | -78.95% | -30.52% | -1.57% | +58.44% | -40.11% | -1.87 | 0.85 |
| `lrr_tqqq_sqqq` | DEMOTED | 65 | -44.75% | -90.33% | -50.28% | -21.33% | +99.63% | -50.55% | -1.38 | 0.77 |
| `lrs200_tqqq` | RETIRED | 65 | -40.47% | -87.03% | -42.81% | -13.86% | +60.68% | -45.21% | -2.55 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | DEMOTED | 65 | -30.47% | -76.09% | -27.28% | +1.67% | +48.23% | -32.22% | -1.24 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `audit` {"strategy": "btc_proxy_mstr_coin", "reason": "excess -27.3% < -15% at n=65≥63"}
- `audit` {"strategy": "buffer_hibeta", "reason": "excess -27.2% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.1004}
- `audit` {"strategy": "ftlt_hibeta", "reason": "excess -39.4% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.9152}
- `audit` {"strategy": "ftlt_hibeta_psq", "reason": "excess -38.6% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4868}
- `audit` {"strategy": "ftlt_moc", "reason": "excess -18.6% < -15% at n=65≥63"}
- `audit` {"strategy": "hibeta_basket", "reason": "excess -32.9% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.3956}
- `audit` {"strategy": "holygrail_hibeta", "reason": "excess -27.6% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "holygrail_hibeta", "z": -2.1798}
- `audit` {"strategy": "lrr_tqqq", "reason": "excess -30.5% < -15% at n=65≥63"}
- `audit` {"strategy": "lrr_tqqq_sqqq", "reason": "excess -50.3% < -15% at n=65≥63"}
- `audit` {"strategy": "lrs200_tqqq", "reason": "excess -42.8% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.5476}
- `audit` {"strategy": "simple_hibeta", "reason": "excess -28.8% < -15% at n=65≥63"}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.1108}
- `audit` {"strategy": "simple_rsi_uvxy", "reason": "excess -29.0% < -15% at n=65≥63"}
- `audit` {"strategy": "sma200_buffer_tqqq", "reason": "excess -30.5% < -15% at n=65≥63"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `0638a39583078dbb`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.99
- 무엇이 바뀌었나: 2026-12-28 대비 상태 전이는 없고, retail 표시 선두 mom_top5_ndx도 EVALUATING·actionable=false로 동일하다. 전일 미결 요청의 지표와 비교하면 buffer_hibeta의 z는 -2.1533에서 -2.1004로 개선됐지만, ftlt_hibeta는 -2.8558에서 -2.9152로 악화했다. ftlt_hibeta_psq·hibeta_basket·holygrail_hibeta·simple_hibeta도 하방 괴리가 확대됐다. overnight_qqq는 전일 반올림 누적수익률 -9.80%에서 -10.25%로 손실이 확대됐지만 z는 0.9835에서 1.0033으로 상승했다. 절대손익 악화와 기대 대비 괴리 변화는 구분해야 한다. 전일 전체 지표가 없어 나머지 일간 변화는 확정하지 않는다.
- 판단 근거: 추천 가능한 retail 전략 중 CANDIDATE 또는 LIVE_READY가 없어 신규 전략 배분을 보류한다. mom_top5_ndx는 누적수익률 +8.25%, z=0.6848이지만 EVALUATING이므로 추천할 수 없다. 고베타 전략들의 반복적인 하방 괴리는 단순 노이즈보다 불리한 공통 노출·레짐 민감도를 우선 조사할 근거다. 다만 비용별 원장과 보유·체결 자료가 없어 수수료, 레짐, 계산 오류의 기여를 확정할 수 없다. overnight_qqq의 z=1.0033은 음의 백테스트 기대 대비 상방 괴리이며, 누적수익률 -10.25%와 함께 보면 구조적 개선의 증거로 부족하다. 추가 강등을 뒷받침하는 새로운 검증 결과는 없어 결정론적 상태를 유지한다. confidence는 추천 보류 판단에 대한 확신이며 원인 진단의 확신은 아니다.
- 관찰 항목:
  - mom_top5_ndx: EVALUATING 유지 여부와 신호·체결·비용 차감 후 성과의 재현성.
  - buffer_hibeta·holygrail_hibeta: 지속되는 하방 괴리와 방어 신호의 실제 집행 여부.
  - dualmom_trend_ndx: n=15, 누적수익률·변동성 0이 정상 현금 대기인지 확인.
  - 분배락 가격·분배금의 누락 또는 중복 반영 여부와 기존 데이터·비용 감사의 해소 결과.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사에 병합한다. 12-28 전체 지표와 12-29 원천 가격·장부 최종일·n 산식, 상태 전이 규칙·버전 및 지연 경보 해소 결과를 확보한다. 분배락 가격·분배금 처리와 mom_top5_ndx의 손익 경로를 검증한다. 거래별 총손익과 비용을 분리해 ≤$10 매수 무료, 매도 SEC/TAF 최소 $0.01, 주간 환전 0.05% 적용 및 중복 차감을 확인한다.
  - `investigate_divergence` [high] ftlt_hibeta — 오늘 및 기존 고베타 묶음 조사에 병합한다. z=-2.9152와 관련 retail 전략들의 지속적인 하방 괴리를 공통 보유 노출, 방어 신호 발생·집행, 비용 및 잔차로 분해한다. buffer_hibeta의 개선과 ftlt_hibeta_psq·hibeta_basket·holygrail_hibeta·simple_hibeta의 악화를 대조한다. 불리한 노출·레짐 민감도를 우선 검증하되 상관된 전략을 독립 증거로 중복 계산하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=65, 누적수익률 -10.25%, z=1.0033으로 병합 갱신한다. 전일 대비 절대손실 확대와 기대 대비 상방 괴리 확대를 구분한다. 백테스트와 기간·수익률 정의·체결 시각·비용·노출 조건을 맞춰 비교하며 노이즈를 우선 가설로 유지하고 비용과 시장 노출 기여를 분리한다.
  - `audit` [low] dualmom_trend_ndx — 기존 정상 대기 감사를 n=15로 병합 갱신한다. 누적수익률·변동성 0이 추세 필터에 따른 현금 대기인지 신호·체결·가격 누락인지 원장으로 확인한다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
