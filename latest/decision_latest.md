# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-23T21:32:50+00:00`  ·  ET 세션: `2026-12-23`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
- 결정론적 · LLM 없음 · **주문 없음** · 멱등(같은 세션 날짜 재실행 = 동일 결과).
- 규칙: `docs/loop/decision_rules.md` (사전등록 2026-09-29). 기대치: `docs/loop/backtest_expectations.json`.

## 오늘의 판단

- **실계좌 추천 없음 — 기본 DCA 유지 (CANDIDATE 이상 전략 없음)**
  - 관찰 선두(추천 아님): `mom_top5_ndx` — 상태 EVALUATING
- **레버ETP 관찰 선두(추천 아님)**: `holy_grail` — 상태 EVALUATING

## 오늘 상태 변화

| 전략 | 그룹 | 어제 | 오늘 | 사유 |
|---|---|---|---|---|
| `ftlt_hibeta` | 실계좌 | DEMOTED | **RETIRED** | z -2.88 < -2.0 at n=62≥42 |
| `ftlt_hibeta_psq` | 실계좌 | DEMOTED | **RETIRED** | z -2.45 < -2.0 at n=62≥42 |
| `hibeta_basket` | 실계좌 | DEMOTED | **RETIRED** | z -2.35 < -2.0 at n=62≥42 |
| `lrs200_tqqq` | 레버ETP | DEMOTED | **RETIRED** | z -2.62 < -2.0 at n=62≥42 |
| `simple_hibeta` | 실계좌 | DEMOTED | **RETIRED** | z -2.05 < -2.0 at n=62≥42 |

### 실계좌 (16)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mom_top5_ndx` | EVALUATING | 62 | +10.55% | +51.32% | +18.71% | +46.72% | +27.09% | -5.40% | 0.83 | 0.13 |
| `ftlt_1x` | EVALUATING | 62 | -2.15% | -8.59% | +6.50% | +34.52% | +31.47% | -15.26% | 0.61 | 0.52 |
| `ep_gap_swing` | EVALUATING | 62 | -4.38% | -16.89% | +4.20% | +32.22% | +12.37% | -7.15% | 0.41 | 0.16 |
| `qqq_bh` (벤치) | EVALUATING | 62 | -8.31% | -30.13% | +0.00% | +28.02% | +33.59% | -19.90% | 0.00 | 0.57 |
| `overnight_qqq` | EVALUATING | 62 | -9.07% | -32.26% | -0.75% | +27.27% | +23.03% | -11.95% | 1.07 | 0.15 |
| `lrs200_qqq` | EVALUATING | 62 | -14.82% | -48.44% | -7.36% | +20.66% | +19.96% | -17.17% | -0.91 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 12 | +0.00% | +0.00% | -4.15% | -10.84% | +0.00% | +0.00% | -0.69 | 0.00 |
| `resid_mom_ndx` | WARMUP | 12 | -0.87% | -18.16% | -5.02% | -11.72% | +27.95% | -5.46% | -1.62 | 0.18 |
| `lowvol_ndx` | WARMUP | 12 | -1.92% | -35.86% | -6.09% | -12.78% | +14.00% | -4.14% | -1.24 | 0.30 |
| `hi52_mom_ndx` | WARMUP | 12 | -2.90% | -49.03% | -7.09% | -13.78% | +15.40% | -5.35% | -1.88 | 0.30 |
| `holygrail_hibeta` | DEMOTED | 62 | -29.51% | -76.42% | -26.30% | +1.72% | +47.06% | -35.27% | -2.12 | 0.68 |
| `buffer_hibeta` | DEMOTED | 62 | -30.43% | -77.66% | -27.60% | +0.42% | +42.16% | -34.58% | -2.17 | 0.94 |
| `simple_hibeta` | RETIRED | 62 | -30.25% | -77.42% | -27.34% | +0.68% | +62.53% | -40.31% | -2.05 | 0.61 |
| `hibeta_basket` | RETIRED | 62 | -33.14% | -81.04% | -31.58% | -3.56% | +64.57% | -42.84% | -2.35 | 0.65 |
| `ftlt_hibeta_psq` | RETIRED | 62 | -36.85% | -85.02% | -37.28% | -9.26% | +59.72% | -44.26% | -2.45 | 0.89 |
| `ftlt_hibeta` | RETIRED | 62 | -37.31% | -85.47% | -38.02% | -10.00% | +56.36% | -42.54% | -2.88 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 62 | +20.81% | +118.38% | +27.59% | +55.60% | +104.67% | -46.73% | 0.63 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 62 | +3.29% | +14.30% | +11.91% | +39.93% | +6.74% | -1.61% | 0.56 | 0.03 |
| `overnight_tqqq` | EVALUATING | 62 | -6.13% | -22.76% | +2.43% | +30.45% | +66.62% | -23.02% | 0.69 | 0.28 |
| `ftlt` | EVALUATING | 62 | -13.21% | -44.31% | -5.49% | +22.53% | +98.48% | -41.95% | -0.43 | 0.63 |
| `voltarget_3x` | EVALUATING | 62 | -14.09% | -46.60% | -6.51% | +21.51% | +30.32% | -21.48% | -1.14 | 0.61 |
| `rsi2_tqqq` | EVALUATING | 62 | -14.77% | -48.33% | -7.30% | +20.71% | +53.18% | -23.88% | -0.56 | 0.99 |
| `nine_sig` | EVALUATING | 62 | -19.38% | -58.93% | -12.86% | +15.15% | +52.20% | -32.80% | -0.84 | 0.45 |
| `ftlt_moc` | EVALUATING | 62 | -23.26% | -66.37% | -17.70% | +10.32% | +101.81% | -48.09% | -1.19 | 0.86 |
| `simple_rsi_uvxy` | EVALUATING | 62 | -30.72% | -78.04% | -28.02% | +0.00% | +98.61% | -51.10% | -1.41 | 0.63 |
| `tqqq_bh` (벤치) | EVALUATING | 62 | -30.72% | -78.04% | -28.02% | +0.00% | +98.61% | -51.10% | -1.37 | 0.63 |
| `lrr_tqqq` | EVALUATING | 62 | -32.68% | -80.50% | -30.90% | -2.88% | +59.82% | -40.11% | -1.95 | 0.81 |
| `sma200_buffer_tqqq` | EVALUATING | 62 | -32.68% | -80.50% | -30.90% | -2.88% | +59.82% | -40.11% | -1.93 | 0.85 |
| `lrr_tqqq_sqqq` | EVALUATING | 62 | -45.49% | -91.85% | -52.00% | -23.98% | +101.82% | -49.83% | -1.46 | 0.76 |
| `lrs200_tqqq` | RETIRED | 62 | -40.47% | -88.27% | -43.19% | -15.17% | +62.09% | -45.21% | -2.62 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | EVALUATING | 62 | -30.47% | -77.72% | -27.66% | +0.35% | +49.36% | -32.22% | -1.30 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.1655}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.8797}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.4547}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.3505}
- `investigate_divergence` {"strategy": "holygrail_hibeta", "z": -2.1249}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.6211}
- `investigate_divergence` {"strategy": "simple_hibeta", "z": -2.0541}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (gpt-6-astra)

- 상태: **채택(accepted)** · 모델 `gpt-6-astra` · 시도 1회 · prompt_hash `d740a2184395efaf`
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.99
- 무엇이 바뀌었나: 전일 대비 ftlt_hibeta, ftlt_hibeta_psq, hibeta_basket, simple_hibeta와 lrs200_tqqq가 DEMOTED에서 RETIRED로 전환됐다. 앞의 네 retail 전략은 전일 대비 z가 개선됐지만 여전히 -2 미만이다. 따라서 은퇴 전환을 당일 괴리 확대와 혼동하면 안 된다. buffer_hibeta는 z=-2.0958에서 -2.1655로 악화했고, holygrail_hibeta는 -2.1775에서 -2.1249로 개선됐으며 둘 다 DEMOTED를 유지했다. overnight_qqq는 누적수익률이 전일 약 -8.73%에서 -9.07%로, z는 1.2345에서 1.0727로 하락했다. mom_top5_ndx의 EVALUATING 및 추천 불가 상태는 그대로다. 전일 전체 지표가 없어 나머지 전략의 일간 손익 변화는 판정하지 않는다.
- 판단 근거: 추천 가능한 retail 전략 중 CANDIDATE 또는 LIVE_READY가 없어 전략 배분을 보류한다. mom_top5_ndx는 누적수익률 +10.55%, z=0.8339이나 EVALUATING이므로 추천할 수 없다. 고베타 전략들의 반복적인 하방 괴리는 불리한 공통 노출·레짐 민감도를 우선 조사할 근거다. 다만 상관된 전략의 부진은 독립 증거가 아니며, 비용 원장과 신호·체결 검증 없이 레짐이나 수수료를 원인으로 확정할 수 없다. overnight_qqq의 양의 z 역시 음의 백테스트 기대 대비 상대적 결과일 뿐 구조적 개선 증거는 부족하다. confidence는 배분 보류 판단에 대한 확신이며 원인 판별의 확신이 아니다.
- 관찰 항목:
  - mom_top5_ndx의 상태 전환 여부와 신호·체결·비용 차감 후 성과 검증.
  - buffer_hibeta의 dd_ratio=0.9396과 지속적인 하방 괴리; 백테스트 최대낙폭은 손실 상한이 아니다.
  - dualmom_trend_ndx는 n=12, 누적수익률·변동성 0으로 정상적인 현금 대기인지 확인. 다른 WARMUP 전략도 짧은 표본의 연환산 성과를 과대해석하지 않는다.
  - 비용·규제 변경은 확인되지 않았으므로 번들의 비용 조건을 유지한다. 미확인 TAF 중단을 비용 절감에 반영하지 않는다.
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [high]  — 기존 고우선순위 감사에 병합한다. 12-22 전체 지표와 12-23 원천 가격·장부·n 산식, 기존 지연 경보 해소 결과를 확보한다. 과거에도 n≥42 및 z<-2였던 전략들이 오늘 RETIRED로 전환된 이유를 상태 전이 규칙·지속기간·적용 버전으로 확인한다. mom_top5_ndx의 손익 경로와 dualmom_trend_ndx의 정상 대기를 검증하고, 거래별 총손익과 비용을 분리해 ≤$10 매수 무료·매도 SEC/TAF 최소 $0.01·주간 환전 0.05% 적용과 중복 차감을 확인한다.
  - `investigate_divergence` [high] ftlt_hibeta — 오늘 및 기존 고베타 묶음 조사에 병합한다. ftlt_hibeta·ftlt_hibeta_psq·hibeta_basket·simple_hibeta의 은퇴와 buffer_hibeta·holygrail_hibeta의 지속적인 강등 상태를 공통 보유 노출, 방어 신호 발생·집행, 비용 및 잔차로 분해한다. 레짐 민감도를 우선 가설로 검증하되 단기 노이즈·계산 오류를 배제하지 않고 상관된 전략을 독립 증거로 중복 계산하지 않는다.
  - `investigate_divergence` [medium] overnight_qqq — 기존 조사를 n=62, 누적수익률 -9.07%, z=1.0727로 병합 갱신한다. 전일 대비 절대손실 확대와 백테스트 기대 대비 상방 괴리 축소를 구분한다. 동일 기간·수익률 정의·체결 시각·비용·노출 조건에서 비교하고, 노이즈를 우선 가설로 유지하면서 비용과 시장 노출 기여를 분리한다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
