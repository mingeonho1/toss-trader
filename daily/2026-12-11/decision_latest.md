# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-10T21:32:19+00:00`  ·  ET 세션: `2026-12-10`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
- 결정론적 · LLM 없음 · **주문 없음** · 멱등(같은 세션 날짜 재실행 = 동일 결과).
- 규칙: `docs/loop/decision_rules.md` (사전등록 2026-09-29). 기대치: `docs/loop/backtest_expectations.json`.

## 오늘의 판단

- **실계좌 추천 없음 — 기본 DCA 유지 (CANDIDATE 이상 전략 없음)**
  - 관찰 선두(추천 아님): `mom_top5_ndx` — 상태 EVALUATING
- **레버ETP 관찰 선두(추천 아님)**: `holy_grail` — 상태 EVALUATING

## 오늘 상태 변화

| 전략 | 그룹 | 어제 | 오늘 | 사유 |
|---|---|---|---|---|
| `lrr_tqqq` | 레버ETP | DEMOTED | **EVALUATING** | DEMOTED→EVALUATING |
| `simple_rsi_uvxy` | 레버ETP | EVALUATING | **DEMOTED** | z -2.09 < -2.0 at n=53≥42 |
| `sma200_buffer_tqqq` | 레버ETP | DEMOTED | **EVALUATING** | DEMOTED→EVALUATING |
| `tqqq_bh` | 레버ETP | EVALUATING | **DEMOTED** | z -2.07 < -2.0 at n=53≥42 |

### 실계좌 (16)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mom_top5_ndx` | EVALUATING | 53 | -1.71% | -8.02% | +13.80% | +54.18% | +14.96% | -5.40% | 0.61 | 0.13 |
| `ep_gap_swing` | EVALUATING | 53 | -4.38% | -19.51% | +11.05% | +51.43% | +13.39% | -7.15% | 0.92 | 0.16 |
| `ftlt_1x` | EVALUATING | 53 | -5.80% | -25.15% | +9.55% | +49.93% | +32.81% | -15.26% | 0.97 | 0.52 |
| `overnight_qqq` | EVALUATING | 53 | -10.39% | -41.00% | +4.64% | +45.02% | +24.18% | -11.95% | 1.62 | 0.15 |
| `qqq_bh` (벤치) | EVALUATING | 53 | -14.38% | -52.87% | +0.00% | +40.38% | +33.92% | -19.90% | 0.00 | 0.57 |
| `lrs200_qqq` | EVALUATING | 53 | -14.82% | -54.03% | -0.51% | +39.87% | +21.54% | -17.17% | -0.03 | 0.68 |
| `holygrail_hibeta` | EVALUATING | 53 | -27.02% | -78.28% | -15.98% | +24.40% | +50.24% | -35.27% | -1.49 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 3 | +0.00% | +0.00% | +2.70% | +8.37% | +0.00% | +0.00% | 0.76 | 0.00 |
| `lowvol_ndx` | WARMUP | 3 | -2.07% | -92.81% | +0.61% | +6.28% | +15.16% | -2.07% | 0.29 | 0.15 |
| `hi52_mom_ndx` | WARMUP | 3 | -2.19% | -93.87% | +0.48% | +6.15% | +16.16% | -2.19% | 0.24 | 0.12 |
| `resid_mom_ndx` | WARMUP | 3 | -3.28% | -98.50% | -0.64% | +5.04% | +25.02% | -3.28% | -0.45 | 0.11 |
| `buffer_hibeta` | DEMOTED | 53 | -30.43% | -82.76% | -20.75% | +19.63% | +45.46% | -34.58% | -1.79 | 0.94 |
| `simple_hibeta` | DEMOTED | 53 | -36.60% | -89.01% | -30.05% | +10.34% | +62.01% | -38.84% | -2.37 | 0.58 |
| `ftlt_hibeta` | DEMOTED | 53 | -40.26% | -91.76% | -35.99% | +4.39% | +56.92% | -42.37% | -2.92 | 0.82 |
| `hibeta_basket` | DEMOTED | 53 | -40.30% | -91.79% | -36.06% | +4.33% | +64.18% | -42.41% | -2.81 | 0.64 |
| `ftlt_hibeta_psq` | DEMOTED | 53 | -40.37% | -91.84% | -36.18% | +4.21% | +60.60% | -44.26% | -2.54 | 0.89 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 53 | +18.98% | +132.13% | +32.90% | +73.29% | +112.04% | -46.73% | 0.94 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 53 | +0.00% | +0.00% | +15.52% | +55.91% | +0.00% | +0.00% | 0.81 | 0.00 |
| `overnight_tqqq` | EVALUATING | 53 | -12.51% | -47.48% | +2.24% | +42.62% | +69.76% | -23.02% | 0.65 | 0.28 |
| `rsi2_tqqq` | EVALUATING | 53 | -14.77% | -53.91% | -0.46% | +39.93% | +57.57% | -23.88% | -0.03 | 0.99 |
| `voltarget_3x` | EVALUATING | 53 | -17.16% | -59.84% | -3.30% | +37.09% | +31.90% | -21.48% | -0.67 | 0.61 |
| `ftlt` | EVALUATING | 53 | -22.37% | -70.69% | -9.80% | +30.58% | +103.06% | -41.95% | -0.59 | 0.63 |
| `nine_sig` | EVALUATING | 53 | -26.78% | -77.92% | -15.65% | +24.74% | +53.01% | -32.80% | -1.06 | 0.45 |
| `ftlt_moc` | EVALUATING | 53 | -27.98% | -79.52% | -17.20% | +23.19% | +108.21% | -48.09% | -1.18 | 0.86 |
| `lrr_tqqq_sqqq` | EVALUATING | 53 | -30.55% | -82.91% | -20.93% | +19.45% | +103.25% | -47.37% | -0.63 | 0.72 |
| `lrr_tqqq` | EVALUATING | 53 | -32.68% | -85.31% | -24.05% | +16.33% | +64.62% | -40.11% | -1.66 | 0.81 |
| `sma200_buffer_tqqq` | EVALUATING | 53 | -32.68% | -85.31% | -24.05% | +16.33% | +64.62% | -40.11% | -1.64 | 0.85 |
| `lrs200_tqqq` | DEMOTED | 53 | -40.47% | -91.90% | -36.35% | +4.04% | +66.97% | -45.21% | -2.39 | 0.74 |
| `simple_rsi_uvxy` | DEMOTED | 53 | -42.83% | -93.34% | -40.38% | +0.00% | +99.47% | -51.10% | -2.09 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 53 | -42.83% | -93.34% | -40.38% | +0.00% | +99.47% | -51.10% | -2.07 | 0.63 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | EVALUATING | 53 | -30.47% | -82.82% | -20.82% | +19.57% | +53.29% | -32.22% | -1.04 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.9182}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.5404}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.8088}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.3883}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.3698}
- `investigate_divergence` {"strategy": "simple_rsi_uvxy", "z": -2.0906}
- `regime_note` {"qqq_return": -0.0333, "reason": "QQQ moved 3%+ today"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `2dd34fefe2345375`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.99
- 무엇이 바뀌었나: 전일 대비 retail 표시 선두는 mom_top5_ndx로 유지됐고 retail 상태 변경은 없다. lrr_tqqq와 sma200_buffer_tqqq는 DEMOTED에서 EVALUATING으로 복귀했지만 실계좌 추천 대상은 아니다. simple_rsi_uvxy는 z=-2.0906으로 다시 DEMOTED가 되어 12월 3일 복귀가 지속되지 못했다. 전일 요청에 기록된 z와 비교하면 ftlt_hibeta는 -3.1867→-2.9182, ftlt_hibeta_psq는 -2.9708→-2.5404로 하방 괴리가 축소됐고, hibeta_basket은 -2.6207→-2.8088, simple_hibeta는 -2.1591→-2.3698로 확대됐다. 이는 절대손익 개선·악화와 구분해야 한다. 오늘 시장 급락 요청에는 -3.33%가 기록됐지만 전일 전체 성과가 없어 전략별 일간 손익 변화는 확정할 수 없다.
- 판단 근거: 추천 가능한 retail 전략 중 CANDIDATE 또는 LIVE_READY가 없으므로 DCA 유지와 전략 배분 0을 선택한다. 표시 선두 mom_top5_ndx도 EVALUATING이며 누적수익률 -1.71%, z=0.6148로 추천 자격이 없다. 고베타 전략들의 반복적인 하방 괴리는 불리한 시장 노출·레짐을 우선 가설로 볼 근거가 있으나, 공통 노출과 미결 데이터 감사를 고려하면 원인을 확정할 수 없다. 수수료 주도라는 증거도 없으며 비용 원장으로 분해해야 한다. overnight_qqq의 z=1.6164는 음의 백테스트 기대 대비 상방 괴리이지 수익성 입증이 아니다. 추가 강등을 정당화할 새 증거는 부족하여 결정론적 상태를 유지한다. confidence는 추천 보류 판단의 확신이며 원인 판별의 확신이 아니다.
- 관찰 항목:
  - mom_top5_ndx와 ep_gap_swing의 상대적 방어 성과가 비용 차감 후에도 유지되는지 관찰한다.
  - ftlt_hibeta·ftlt_hibeta_psq·hibeta_basket·simple_hibeta의 공통 노출과 전략별 방어 신호 차이를 확인한다.
  - dualmom_trend_ndx·hi52_mom_ndx·lowvol_ndx·resid_mom_ndx는 n=3이므로 연율화 수익률과 초기 z를 장기 성과로 해석하지 않는다.
  - 스카우트의 비용 변경 메모는 계좌 적용이 미확인이다. 제공된 비용 가정을 유지하고 실제 청구 자료로 확인한다.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사를 병합 갱신한다. 전일 전체 지표, 원천 가격 시각·장부 최종일·n 산식과 기존 지연 경보 해소 결과를 확보한다. mom_top5_ndx는 현재 누적수익률이 0이 아니므로 과거 무수익 상태 점검을 신호·체결·손익 발생 경로 검증으로 갱신한다. 거래별 비용 전후 손익으로 ≤$10 매수 무료, 매도 SEC/TAF 최소 $0.01, 주간 환전 0.05% 적용 및 중복 차감을 확인한다.
  - `investigate_divergence` [high] ftlt_hibeta — 기존 고베타 조사를 z=-2.9182 기준으로 통합 갱신한다. ftlt_hibeta_psq의 괴리 축소와 hibeta_basket·simple_hibeta의 확대를 공통 보유 노출, 방어 신호 발생·집행, 비용 및 잔차로 분해한다. 불리한 노출·레짐을 우선 검증하되 노이즈와 계산 오류를 배제하지 않고 상관된 전략을 독립 증거로 중복 계산하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=53, 누적수익률 -10.39%, z=1.6164로 갱신한다. 음의 백테스트 기대 대비 상방 괴리를 동일 기간·수익률 정의·체결 시각·비용·노출 구간으로 비교한다. 노이즈를 우선 가설로 두되 비용과 시장 노출 기여를 분리하고 구조적 개선 판단은 보류한다.
  - `regime_note` [medium]  — 오늘 열린 -3.33% 시장 급락 요청에 병합한다. retail 전략의 보유 노출·현금 비중·방어 신호와 비용 전후 일간 손익을 대조한다. 과거 급등락 기록과 함께 변동성 구간의 지속성을 점검하되 한 세션만으로 레짐 전환이나 외부 뉴스 원인을 확정하지 않는다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
