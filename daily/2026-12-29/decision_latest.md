# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-28T21:32:49+00:00`  ·  ET 세션: `2026-12-28`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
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
| `mom_top5_ndx` | EVALUATING | 64 | +9.72% | +44.93% | +17.75% | +45.45% | +26.73% | -5.40% | 0.75 | 0.13 |
| `ftlt_1x` | EVALUATING | 64 | -1.95% | -7.56% | +6.50% | +34.21% | +30.99% | -15.26% | 0.60 | 0.52 |
| `ep_gap_swing` | EVALUATING | 64 | -4.38% | -16.40% | +3.99% | +31.70% | +12.17% | -7.15% | 0.40 | 0.16 |
| `qqq_bh` (벤치) | EVALUATING | 64 | -8.12% | -28.74% | +0.00% | +27.71% | +33.08% | -19.90% | 0.00 | 0.57 |
| `overnight_qqq` | EVALUATING | 64 | -9.80% | -33.59% | -1.76% | +25.94% | +22.71% | -11.95% | 0.98 | 0.15 |
| `lrs200_qqq` | EVALUATING | 64 | -14.82% | -47.35% | -7.57% | +20.14% | +19.65% | -17.17% | -0.92 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 14 | +0.00% | +0.00% | -4.36% | -11.36% | +0.00% | +0.00% | -0.68 | 0.00 |
| `resid_mom_ndx` | WARMUP | 14 | -0.38% | -7.18% | -4.74% | -11.75% | +25.78% | -5.46% | -1.45 | 0.18 |
| `lowvol_ndx` | WARMUP | 14 | -0.90% | -16.08% | -5.26% | -12.27% | +13.76% | -4.14% | -0.98 | 0.30 |
| `hi52_mom_ndx` | WARMUP | 14 | -2.21% | -35.09% | -6.59% | -13.59% | +15.12% | -5.35% | -1.62 | 0.30 |
| `holygrail_hibeta` | DEMOTED | 64 | -29.49% | -75.29% | -26.47% | +1.23% | +46.35% | -35.27% | -2.11 | 0.68 |
| `buffer_hibeta` | DEMOTED | 64 | -30.43% | -76.57% | -27.81% | -0.10% | +41.51% | -34.58% | -2.15 | 0.94 |
| `simple_hibeta` | RETIRED | 64 | -30.30% | -76.39% | -27.62% | +0.08% | +61.55% | -40.31% | -2.05 | 0.61 |
| `hibeta_basket` | RETIRED | 64 | -33.15% | -80.03% | -31.80% | -4.09% | +63.57% | -42.84% | -2.34 | 0.65 |
| `ftlt_hibeta_psq` | RETIRED | 64 | -36.83% | -84.07% | -37.46% | -9.75% | +58.81% | -44.26% | -2.44 | 0.89 |
| `ftlt_hibeta` | RETIRED | 64 | -37.29% | -84.53% | -38.19% | -10.49% | +55.51% | -42.54% | -2.86 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 64 | +21.44% | +117.51% | +27.90% | +55.60% | +103.05% | -46.73% | 0.62 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 64 | +3.29% | +13.81% | +11.71% | +39.41% | +6.63% | -1.61% | 0.53 | 0.03 |
| `overnight_tqqq` | EVALUATING | 64 | -7.80% | -27.51% | +0.43% | +28.13% | +65.71% | -23.02% | 0.57 | 0.28 |
| `ftlt` | EVALUATING | 64 | -12.76% | -42.08% | -5.18% | +22.53% | +96.98% | -41.95% | -0.42 | 0.63 |
| `voltarget_3x` | EVALUATING | 64 | -14.00% | -45.29% | -6.61% | +21.10% | +29.86% | -21.48% | -1.14 | 0.61 |
| `rsi2_tqqq` | EVALUATING | 64 | -14.77% | -47.23% | -7.51% | +20.19% | +52.34% | -23.88% | -0.57 | 0.99 |
| `nine_sig` | EVALUATING | 64 | -19.17% | -57.31% | -12.81% | +14.90% | +51.42% | -32.80% | -0.83 | 0.45 |
| `ftlt_moc` | DEMOTED | 64 | -22.86% | -64.45% | -17.39% | +10.32% | +100.26% | -48.09% | -1.18 | 0.86 |
| `simple_rsi_uvxy` | DEMOTED | 64 | -30.36% | -76.47% | -27.71% | +0.00% | +97.13% | -51.10% | -1.38 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 64 | -30.36% | -76.47% | -27.71% | +0.00% | +97.13% | -51.10% | -1.33 | 0.63 |
| `lrr_tqqq` | DEMOTED | 64 | -32.68% | -79.46% | -31.10% | -3.40% | +58.89% | -40.11% | -1.94 | 0.81 |
| `sma200_buffer_tqqq` | DEMOTED | 64 | -32.68% | -79.46% | -31.10% | -3.40% | +58.89% | -40.11% | -1.92 | 0.85 |
| `lrr_tqqq_sqqq` | DEMOTED | 64 | -45.76% | -91.34% | -52.70% | -24.99% | +100.27% | -50.55% | -1.46 | 0.77 |
| `lrs200_tqqq` | RETIRED | 64 | -40.47% | -87.44% | -43.40% | -15.69% | +61.14% | -45.21% | -2.60 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | DEMOTED | 64 | -30.47% | -76.63% | -27.87% | -0.17% | +48.60% | -32.22% | -1.29 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `audit` {"strategy": "btc_proxy_mstr_coin", "reason": "excess -27.9% < -15% at n=64≥63"}
- `audit` {"strategy": "buffer_hibeta", "reason": "excess -27.8% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.1533}
- `audit` {"strategy": "ftlt_hibeta", "reason": "excess -38.2% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.8558}
- `audit` {"strategy": "ftlt_hibeta_psq", "reason": "excess -37.5% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4353}
- `audit` {"strategy": "ftlt_moc", "reason": "excess -17.4% < -15% at n=64≥63"}
- `audit` {"strategy": "hibeta_basket", "reason": "excess -31.8% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.3372}
- `audit` {"strategy": "holygrail_hibeta", "reason": "excess -26.5% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "holygrail_hibeta", "z": -2.1142}
- `audit` {"strategy": "lrr_tqqq", "reason": "excess -31.1% < -15% at n=64≥63"}
- `audit` {"strategy": "lrr_tqqq_sqqq", "reason": "excess -52.7% < -15% at n=64≥63"}
- `audit` {"strategy": "lrs200_tqqq", "reason": "excess -43.4% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.5972}
- `audit` {"strategy": "simple_hibeta", "reason": "excess -27.6% < -15% at n=64≥63"}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.0485}
- `audit` {"strategy": "simple_rsi_uvxy", "reason": "excess -27.7% < -15% at n=64≥63"}
- `audit` {"strategy": "sma200_buffer_tqqq", "reason": "excess -31.1% < -15% at n=64≥63"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `27f1a57a01267d59`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.99
- 무엇이 바뀌었나: 직전 제공 세션인 2026-12-24 대비 오늘 상태 전이는 없고, mom_top5_ndx의 EVALUATING·비실행 상태도 유지됐다. 기존 전략 관측은 n=63에서 64로, dualmom_trend_ndx는 13에서 14로 늘었다. buffer_hibeta의 z는 -2.1890에서 -2.1533, ftlt_hibeta는 -2.8709에서 -2.8558로 소폭 개선됐지만 하방 괴리는 지속된다. overnight_qqq는 직전 기록의 누적수익률 약 -9.00%에서 -9.80%로 손실이 확대됐고 z는 1.0337에서 0.9835로 낮아졌다. 직전 전체 성과표가 없어 나머지 전략의 일간 손익 변화는 단정하지 않는다.
- 판단 근거: 추천 가능한 retail 전략 중 CANDIDATE 또는 LIVE_READY가 없어 전략 배분을 보류한다. mom_top5_ndx는 누적수익률 +9.72%, 최대낙폭 -5.40%, z=0.746이지만 EVALUATING이므로 추천할 수 없다. 고베타 전략들의 반복적인 음의 z는 단기 노이즈만으로 설명하기보다 공통 노출·레짐 민감도를 우선 조사할 근거다. 다만 보유·체결·비용 원장이 없어 레짐이나 수수료를 원인으로 확정할 수 없다. overnight_qqq의 z=0.983도 음의 백테스트 기대 대비 괴리이며 절대수익 개선의 증거는 아니다. 추가 강등을 정당화할 새로운 근거는 부족해 결정론적 상태를 유지한다. confidence는 추천 보류 판단에 대한 확신이며 원인 진단의 확신은 아니다.
- 관찰 항목:
  - mom_top5_ndx: EVALUATING 유지. 성과 지속성과 신호·체결·비용 검증 결과를 관찰한다.
  - buffer_hibeta·holygrail_hibeta: DEMOTED 유지. 소폭 z 개선을 회복이나 복귀 근거로 해석하지 않는다.
  - ftlt_hibeta·ftlt_hibeta_psq·hibeta_basket·simple_hibeta: RETIRED 유지. 공통 노출의 동행을 독립적인 레짐 증거로 중복 계산하지 않는다.
  - dualmom_trend_ndx: n=14에서 누적수익률·변동성 0이 정상 현금 대기인지 확인한다. 다른 WARMUP 전략도 짧은 표본의 연율 수치를 과대해석하지 않는다.
  - 분배금·수정주가 반영 및 비용 감사는 미결이다. scout 메모의 미확인 규제·수수료 정보를 확정 사실로 적용하지 않는다.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사에 병합한다. 12-24 전체 지표와 12-28 원천 가격·장부 최종일·n 산식, 상태 전이 규칙·버전 및 기존 지연 경보 해소 결과를 확보한다. 분배락 가격과 분배금의 누락·중복 반영을 확인하고, 거래별 총손익과 비용을 분리해 ≤$10 매수 무료·매도 SEC/TAF 최소 $0.01·주간 환전 0.05% 적용을 검증한다. mom_top5_ndx의 신호·체결·손익 경로도 확인한다.
  - `investigate_divergence` [high] ftlt_hibeta — 오늘 및 기존 고베타 묶음 조사에 병합한다. z=-2.8558과 관련 retail 전략들의 지속적인 하방 괴리를 공통 보유 노출, 방어 신호 발생·집행, 비용 및 잔차로 분해한다. 불리한 노출·레짐 민감도를 우선 가설로 검증하되 노이즈·계산 오류를 배제하지 않는다. 상관된 전략을 독립 증거로 중복 계산하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=64, 누적수익률 -9.80%, z=0.9835로 병합 갱신한다. 직전 제공 세션 대비 절대손실 확대와 백테스트 기대 대비 상방 괴리 축소를 구분한다. 동일 기간·수익률 정의·체결 시각·비용·노출 조건에서 비교하고 노이즈를 우선 가설로 유지하면서 비용과 시장 노출 기여를 분리한다.
  - `audit` [low] dualmom_trend_ndx — 기존 정상 대기 감사를 n=14로 병합 갱신한다. 누적수익률·변동성 0이 추세 필터에 따른 현금 대기인지 신호·체결·가격 누락인지 원장으로 확인한다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
