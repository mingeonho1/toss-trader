# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-30T21:32:48+00:00`  ·  ET 세션: `2026-12-30`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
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
| `mom_top5_ndx` | EVALUATING | 66 | +7.80% | +33.78% | +17.32% | +47.84% | +26.50% | -5.87% | 0.70 | 0.15 |
| `ftlt_1x` | EVALUATING | 66 | -3.26% | -12.05% | +6.50% | +37.02% | +30.56% | -15.26% | 0.59 | 0.52 |
| `ep_gap_swing` | EVALUATING | 66 | -4.38% | -15.94% | +5.34% | +35.86% | +11.99% | -7.15% | 0.48 | 0.16 |
| `qqq_bh` (벤치) | EVALUATING | 66 | -9.35% | -31.66% | +0.00% | +30.52% | +32.61% | -19.90% | 0.00 | 0.57 |
| `overnight_qqq` | EVALUATING | 66 | -10.19% | -33.87% | -0.85% | +29.67% | +22.38% | -11.95% | 1.10 | 0.15 |
| `lrs200_qqq` | EVALUATING | 66 | -14.82% | -46.30% | -6.22% | +24.30% | +19.36% | -17.17% | -0.73 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 16 | +0.00% | +0.00% | -3.01% | -7.20% | +0.00% | +0.00% | -0.48 | 0.00 |
| `lowvol_ndx` | WARMUP | 16 | -1.85% | -26.95% | -4.88% | -9.07% | +13.57% | -4.14% | -0.83 | 0.30 |
| `resid_mom_ndx` | WARMUP | 16 | -1.90% | -27.55% | -4.93% | -9.12% | +24.38% | -5.46% | -1.42 | 0.18 |
| `hi52_mom_ndx` | WARMUP | 16 | -2.49% | -34.59% | -5.54% | -9.73% | +14.43% | -5.35% | -1.28 | 0.30 |
| `buffer_hibeta` | DEMOTED | 66 | -30.43% | -75.50% | -26.46% | +4.06% | +40.90% | -34.58% | -2.04 | 0.94 |
| `holygrail_hibeta` | DEMOTED | 66 | -31.48% | -76.91% | -27.99% | +2.53% | +45.70% | -35.27% | -2.19 | 0.68 |
| `simple_hibeta` | RETIRED | 66 | -32.27% | -77.92% | -29.15% | +1.37% | +60.65% | -40.31% | -2.12 | 0.61 |
| `hibeta_basket` | RETIRED | 66 | -35.01% | -81.19% | -33.28% | -2.76% | +62.63% | -42.84% | -2.40 | 0.65 |
| `ftlt_hibeta_psq` | RETIRED | 66 | -38.61% | -84.92% | -38.98% | -8.46% | +57.94% | -44.26% | -2.49 | 0.89 |
| `ftlt_hibeta` | RETIRED | 66 | -39.06% | -85.34% | -39.71% | -9.19% | +54.69% | -42.54% | -2.92 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 66 | +16.49% | +80.75% | +25.09% | +55.60% | +101.67% | -46.73% | 0.51 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 66 | +3.29% | +13.36% | +13.05% | +43.57% | +6.53% | -1.61% | 0.59 | 0.03 |
| `overnight_tqqq` | EVALUATING | 66 | -8.38% | -28.57% | +1.14% | +31.66% | +64.74% | -23.02% | 0.62 | 0.28 |
| `voltarget_3x` | EVALUATING | 66 | -14.72% | -46.05% | -6.10% | +24.42% | +29.40% | -21.48% | -1.05 | 0.61 |
| `rsi2_tqqq` | EVALUATING | 66 | -14.77% | -46.18% | -6.16% | +24.35% | +51.53% | -23.88% | -0.46 | 0.99 |
| `ftlt` | EVALUATING | 66 | -16.31% | -49.87% | -7.99% | +22.52% | +95.61% | -41.95% | -0.52 | 0.63 |
| `nine_sig` | EVALUATING | 66 | -21.01% | -59.93% | -13.77% | +16.74% | +50.68% | -32.80% | -0.87 | 0.45 |
| `ftlt_moc` | DEMOTED | 66 | -26.00% | -68.77% | -20.20% | +10.32% | +98.81% | -48.09% | -1.28 | 0.86 |
| `lrr_tqqq` | DEMOTED | 66 | -32.68% | -78.44% | -29.76% | +0.76% | +58.00% | -40.11% | -1.84 | 0.81 |
| `sma200_buffer_tqqq` | DEMOTED | 66 | -32.68% | -78.44% | -29.76% | +0.76% | +58.00% | -40.11% | -1.82 | 0.85 |
| `simple_rsi_uvxy` | DEMOTED | 66 | -33.19% | -79.07% | -30.52% | +0.00% | +95.71% | -51.10% | -1.48 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 66 | -33.19% | -79.07% | -30.52% | +0.00% | +95.71% | -51.10% | -1.44 | 0.63 |
| `lrr_tqqq_sqqq` | DEMOTED | 66 | -43.50% | -89.07% | -47.27% | -16.76% | +99.06% | -50.55% | -1.28 | 0.77 |
| `lrs200_tqqq` | RETIRED | 66 | -40.47% | -86.61% | -42.05% | -11.53% | +60.24% | -45.21% | -2.49 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | DEMOTED | 66 | -30.47% | -75.56% | -26.52% | +3.99% | +47.87% | -32.22% | -1.19 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `audit` {"strategy": "btc_proxy_mstr_coin", "reason": "excess -26.5% < -15% at n=66≥63"}
- `audit` {"strategy": "buffer_hibeta", "reason": "excess -26.5% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.0368}
- `audit` {"strategy": "ftlt_hibeta", "reason": "excess -39.7% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.9214}
- `audit` {"strategy": "ftlt_hibeta_psq", "reason": "excess -39.0% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4926}
- `audit` {"strategy": "ftlt_moc", "reason": "excess -20.2% < -15% at n=66≥63"}
- `audit` {"strategy": "hibeta_basket", "reason": "excess -33.3% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.404}
- `audit` {"strategy": "holygrail_hibeta", "reason": "excess -28.0% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "holygrail_hibeta", "z": -2.1922}
- `audit` {"strategy": "lrr_tqqq", "reason": "excess -29.8% < -15% at n=66≥63"}
- `audit` {"strategy": "lrr_tqqq_sqqq", "reason": "excess -47.3% < -15% at n=66≥63"}
- `audit` {"strategy": "lrs200_tqqq", "reason": "excess -42.1% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.4894}
- `audit` {"strategy": "simple_hibeta", "reason": "excess -29.1% < -15% at n=66≥63"}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.1221}
- `audit` {"strategy": "simple_rsi_uvxy", "reason": "excess -30.5% < -15% at n=66≥63"}
- `audit` {"strategy": "sma200_buffer_tqqq", "reason": "excess -29.8% < -15% at n=66≥63"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `107faf5a5f786312`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.99
- 무엇이 바뀌었나: 2026-12-29 대비 상태 전이는 없고 mom_top5_ndx의 EVALUATING·실행 불가 표시도 유지됐다. 기존 요청에 기록된 전일 지표와 비교하면 buffer_hibeta의 z는 -2.1004에서 -2.0368로 개선됐으나, ftlt_hibeta는 -2.9152에서 -2.9214로 악화됐다. ftlt_hibeta_psq·hibeta_basket·holygrail_hibeta·simple_hibeta도 z가 소폭 악화됐다. overnight_qqq는 누적수익률이 약 -10.25%에서 -10.19%로 개선되고 z도 1.0033에서 1.1013으로 상승했지만 구조적 개선을 뜻하지 않는다. 전일 전체 지표가 없어 나머지 전략의 일간 성과 변화는 판단하지 않는다.
- 판단 근거: 추천 가능한 retail 전략 중 CANDIDATE 또는 LIVE_READY가 없어 신규 전략 배분을 보류한다. mom_top5_ndx는 누적수익률 +7.80%, z=0.6950이지만 EVALUATING이므로 추천할 수 없다. 고베타 전략들의 지속적인 하방 괴리는 불리한 공통 노출·레짐 민감도를 우선 조사할 근거이나, 상관된 전략의 동행을 독립 증거로 볼 수는 없다. overnight_qqq의 상방 괴리는 노이즈를 우선 가설로 유지한다. 거래별 비용·노출 원장이 없어 수수료와 레짐의 기여를 확정하지 않으며 추가 강등 근거도 부족하다. confidence는 추천 보류 판단에 대한 확신이다.
- 관찰 항목:
  - mom_top5_ndx의 결정론적 상태 전환 여부와 신호·체결·손익 경로 검증 결과.
  - buffer_hibeta의 z=-2.0368과 dd_ratio=0.9396: 괴리 축소만으로 회복을 판정하지 않는다.
  - dualmom_trend_ndx는 n=16에서도 누적수익률·변동성이 0이다. 정상 현금 대기인지 확인이 필요하다.
  - 신규 WARMUP 전략은 n=16으로 표본이 짧아 연율 수익률을 장기 기대와 직접 비교하지 않는다.
  - 분배금 처리와 연말 비용 관련 미확인 정보는 원장·공식 확인 전까지 기존 비용 가정을 변경할 근거로 사용하지 않는다.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사에 병합한다. 12-29 전체 지표와 12-30 원천 가격·장부 최종일·n 산식, 상태 전이 규칙·버전 및 지연 경보 해소 결과를 확보한다. 분배락 가격·분배금의 누락과 중복 반영, mom_top5_ndx의 손익 경로를 검증한다. 거래별 총손익과 비용을 분리해 ≤$10 매수 무료, 매도 SEC/TAF 최소 $0.01, 주간 환전 0.05% 적용을 확인한다.
  - `investigate_divergence` [high] ftlt_hibeta — 기존 고베타 묶음 조사에 병합한다. z=-2.9214의 지속적인 하방 괴리와 buffer_hibeta의 개선, ftlt_hibeta_psq·hibeta_basket·holygrail_hibeta·simple_hibeta의 악화를 공통 보유 노출, 방어 신호 발생·집행, 비용 및 잔차로 분해한다. 불리한 노출·레짐 민감도를 우선 검증하되 노이즈와 계산 오류를 배제하지 않고 상관된 전략을 독립 증거로 중복 계산하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=66, 누적수익률 -10.19%, z=1.1013으로 병합 갱신한다. 전일 대비 절대손실 축소와 백테스트 기대 대비 상방 괴리 확대를 구분한다. 동일 기간·수익률 정의·체결 시각·비용·노출 조건으로 비교하고 노이즈를 우선 가설로 유지하면서 비용과 시장 노출 기여를 분리한다.
  - `audit` [low] dualmom_trend_ndx — 기존 정상 대기 감사를 n=16으로 병합 갱신한다. 누적수익률·변동성 0이 추세 필터에 따른 현금 대기인지 신호·체결·가격 누락인지 원장으로 확인한다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
