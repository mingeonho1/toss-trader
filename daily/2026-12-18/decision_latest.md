# 오늘의 판단 (데일리 결정 엔진)

- 생성: `2026-12-17T21:32:52+00:00`  ·  ET 세션: `2026-12-17`  ·  장부: `C:\Users\mingh\github\toss-trader\data\paperlab`
- 결정론적 · LLM 없음 · **주문 없음** · 멱등(같은 세션 날짜 재실행 = 동일 결과).
- 규칙: `docs/loop/decision_rules.md` (사전등록 2026-09-29). 기대치: `docs/loop/backtest_expectations.json`.

## 오늘의 판단

- **실계좌 추천 없음 — 기본 DCA 유지 (CANDIDATE 이상 전략 없음)**
  - 관찰 선두(추천 아님): `mom_top5_ndx` — 상태 EVALUATING
- **레버ETP 관찰 선두(추천 아님)**: `holy_grail` — 상태 EVALUATING

## 오늘 상태 변화

| 전략 | 그룹 | 어제 | 오늘 | 사유 |
|---|---|---|---|---|
| `buffer_hibeta` | 실계좌 | EVALUATING | **DEMOTED** | z -2.12 < -2.0 at n=58≥42 |

### 실계좌 (16)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mom_top5_ndx` | EVALUATING | 58 | +13.98% | +78.34% | +23.26% | +53.96% | +26.34% | -5.40% | 1.20 | 0.13 |
| `ftlt_1x` | EVALUATING | 58 | -1.98% | -8.45% | +8.18% | +38.88% | +32.34% | -15.26% | 0.79 | 0.52 |
| `ep_gap_swing` | EVALUATING | 58 | -4.38% | -17.96% | +5.70% | +36.40% | +12.79% | -7.15% | 0.52 | 0.16 |
| `overnight_qqq` | EVALUATING | 58 | -7.12% | -27.61% | +2.87% | +33.57% | +23.66% | -11.95% | 1.44 | 0.15 |
| `qqq_bh` (벤치) | EVALUATING | 58 | -9.67% | -36.22% | +0.00% | +30.70% | +34.36% | -19.90% | 0.00 | 0.57 |
| `lrs200_qqq` | EVALUATING | 58 | -14.82% | -50.78% | -5.86% | +24.84% | +20.62% | -17.17% | -0.74 | 0.68 |
| `holygrail_hibeta` | EVALUATING | 58 | -27.24% | -75.49% | -21.63% | +9.08% | +48.05% | -35.27% | -1.85 | 0.68 |
| `dualmom_trend_ndx` | WARMUP | 8 | +0.00% | +0.00% | -2.65% | -6.66% | +0.00% | +0.00% | -0.55 | 0.00 |
| `resid_mom_ndx` | WARMUP | 8 | -0.40% | -13.48% | -3.06% | -7.06% | +33.90% | -5.46% | -1.22 | 0.18 |
| `lowvol_ndx` | WARMUP | 8 | -3.16% | -68.52% | -5.87% | -9.87% | +13.89% | -4.14% | -1.48 | 0.30 |
| `hi52_mom_ndx` | WARMUP | 8 | -3.87% | -75.84% | -6.60% | -10.61% | +17.34% | -5.35% | -2.14 | 0.30 |
| `simple_hibeta` | DEMOTED | 58 | -28.35% | -77.10% | -23.17% | +7.54% | +64.14% | -40.31% | -1.82 | 0.61 |
| `buffer_hibeta` | DEMOTED | 58 | -30.43% | -79.89% | -26.10% | +4.60% | +43.53% | -34.58% | -2.12 | 0.94 |
| `hibeta_basket` | DEMOTED | 58 | -31.46% | -81.17% | -27.60% | +3.11% | +66.29% | -42.84% | -2.14 | 0.65 |
| `ftlt_hibeta_psq` | DEMOTED | 58 | -34.81% | -84.92% | -32.61% | -1.91% | +61.29% | -44.26% | -2.24 | 0.89 |
| `ftlt_hibeta` | DEMOTED | 58 | -35.29% | -85.40% | -33.35% | -2.64% | +57.78% | -42.54% | -2.63 | 0.82 |

### 레버ETP (14)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `holy_grail` | EVALUATING | 58 | +21.42% | +135.82% | +29.58% | +60.28% | +107.72% | -46.73% | 0.75 | 0.72 |
| `hot_rvol_swing` | EVALUATING | 58 | +3.18% | +14.86% | +13.31% | +44.01% | +6.81% | -1.16% | 0.65 | 0.02 |
| `overnight_tqqq` | EVALUATING | 58 | -1.32% | -5.39% | +8.92% | +39.63% | +68.33% | -23.02% | 1.09 | 0.28 |
| `ftlt` | EVALUATING | 58 | -12.78% | -45.36% | -3.50% | +27.20% | +101.31% | -41.95% | -0.36 | 0.63 |
| `rsi2_tqqq` | EVALUATING | 58 | -14.77% | -50.67% | -5.81% | +24.90% | +55.00% | -23.88% | -0.46 | 0.99 |
| `voltarget_3x` | EVALUATING | 58 | -14.81% | -50.76% | -5.85% | +24.85% | +31.18% | -21.48% | -1.06 | 0.61 |
| `nine_sig` | EVALUATING | 58 | -21.01% | -64.75% | -13.41% | +17.29% | +53.38% | -32.80% | -0.89 | 0.45 |
| `ftlt_moc` | EVALUATING | 58 | -26.40% | -74.10% | -20.38% | +10.32% | +104.23% | -48.09% | -1.29 | 0.86 |
| `lrr_tqqq` | EVALUATING | 58 | -32.68% | -82.62% | -29.40% | +1.30% | +61.82% | -40.11% | -1.92 | 0.81 |
| `sma200_buffer_tqqq` | EVALUATING | 58 | -32.68% | -82.62% | -29.40% | +1.30% | +61.82% | -40.11% | -1.90 | 0.85 |
| `lrr_tqqq_sqqq` | EVALUATING | 58 | -41.70% | -90.80% | -43.78% | -13.08% | +104.14% | -47.37% | -1.27 | 0.72 |
| `simple_rsi_uvxy` | DEMOTED | 58 | -33.55% | -83.59% | -30.70% | +0.00% | +100.84% | -51.10% | -1.57 | 0.63 |
| `tqqq_bh` (벤치) | DEMOTED | 58 | -33.55% | -83.59% | -30.70% | +0.00% | +100.84% | -51.10% | -1.53 | 0.63 |
| `lrs200_tqqq` | DEMOTED | 58 | -40.47% | -89.91% | -41.70% | -10.99% | +64.12% | -45.21% | -2.61 | 0.74 |

### 탐색 (1)

| 전략 | 상태 | n | 누적 | 연환산 | vs QQQ | vs TQQQ | vol | MDD | z | DD비율 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `btc_proxy_mstr_coin` | EVALUATING | 58 | -30.47% | -79.94% | -26.17% | +4.54% | +50.99% | -32.22% | -1.28 | 0.67 |

## 방출된 작업요청 (data/loop/requests.jsonl)

- `investigate_divergence` {"strategy": "buffer_hibeta", "z": -2.1151}
- `investigate_divergence` {"strategy": "ftlt_hibeta", "z": -2.6302}
- `investigate_divergence` {"strategy": "ftlt_hibeta_psq", "z": -2.2383}
- `investigate_divergence` {"strategy": "hibeta_basket", "z": -2.1432}
- `investigate_divergence` {"strategy": "lrs200_tqqq", "z": -2.6106}
- `regime_note` {"qqq_return": 0.0432, "reason": "QQQ moved 3%+ today"}

## 주의

- 상태·지표는 페이퍼 장부만으로 산출(실주문 없음). 실거래 전환은 부록 v3대로 사용자 승인 필요.
- vs QQQ/TQQQ 는 **누적 로그 초과**. z 는 백테스트 기대 대비 표준화 점수(z<0 = 기대 미달).

## 🤖 LLM 판단 (claude-opus-5-5)

- 상태: **채택(accepted)** · 모델 `claude-opus-5-5` · 시도 2회 · prompt_hash `253c8113c730f3bd`
- codex(gpt-6-astra) 실패 → Claude 폴백 · 사유: rc=1: chase more credits or try again at Dec 22nd, 2026 8:45 AM.
ERROR: You’ve hit your usage limit. Visit https://chatgpt.com/settings/usage to purchase more credits or try again at Dec 22nd, 2026 8:45 AM.
- 입장(stance): **hold_dca** · 추천 전략: `None` · 슬리브 0.0% · confidence 0.78
- 무엇이 바뀌었나: buffer_hibeta가 EVALUATING에서 DEMOTED로 강등됐다(z -2.12 < -2.0, n=58). 12-16에 DEMOTED에서 EVALUATING으로 복귀한 지 1세션 만이어서, 경계값 근처에서 상태가 왕복하는 패턴이 나타났다. QQQ는 당일 +4.32% 급등했다(regime_note). 고베타 계열의 z는 전일 대비 대체로 개선됐다(ftlt_hibeta -2.93→-2.63, ftlt_hibeta_psq -2.49→-2.24, hibeta_basket -2.44→-2.14). 반면 lrs200_tqqq는 -2.38→-2.61로 악화됐다. 추천 슬롯은 retail mom_top5_ndx, leverage holy_grail로 변동이 없고, 둘 다 actionable=false다.
- 판단 근거: 결정론적 상태 기준으로 실계좌(retail) 그룹에 CANDIDATE나 LIVE_READY 전략이 없다. 따라서 추천할 수 없고 hold_dca를 유지한다. retail 선두인 mom_top5_ndx는 n=58, cum +13.98%, excess_qqq +23.26%, z=1.20, mdd -5.40%다. 백테스트 기대(연 로그 초과수익 +0.246) 방향과 같아 양호하지만 아직 EVALUATING 상태다. 지난 루프 감사에서 점프는 CONFIRMED로 확인됐다. 그래도 같은 기간 QQQ가 -9.67%인 하락 구간에서 나온 성과다. 표본도 n=58로 짧아 이 수치를 레짐 우위로 일반화하기는 이르다. 노이즈 가능성도 배제할 수 없다. 고베타 계열(buffer_hibeta z=-2.12, ftlt_hibeta -2.63, ftlt_hibeta_psq -2.24, hibeta_basket -2.14)의 하방 괴리는 계속되고 있다. 수수료 구조(≤$10 매수 무료, 매도 최소 $0.01)를 감안하면 비용으로 설명할 규모가 아니다. QQQ 하락 구간(-9.67%)에서 고베타 노출이 손실을 키운 것, 즉 레짐·노출 효과가 주된 가설이다. 이 전략들은 상관돼 있어 독립 증거로 중복 계산하지 않는다. 오늘 QQQ +4.32% 급등에도 고베타 계열의 z는 개선됐지만 여전히 -2를 밑돈다. ep_gap_swing(z 0.52), ftlt_1x(z 0.79), overnight_qqq(z 1.44)는 QQQ 대비 상대 성과가 양수다. 그러나 절대 누적수익은 모두 음수이고 상태도 EVALUATING이라 추천 근거가 되지 않는다. 레버리지 그룹(holy_grail 등)과 벤치마크·_moc·explore 그룹은 규칙상 추천 대상에서 제외된다.
- 관찰 항목:
  - mom_top5_ndx: z 1.20, cum +13.98%를 유지하며 CANDIDATE 승격 조건에 도달하는지, 급등일 이후 상대성과가 유지되는지
  - buffer_hibeta: z가 -2.0 경계에서 DEMOTED↔EVALUATING을 반복하는지(히스테리시스 폭 점검)
  - 고베타 묶음(ftlt_hibeta, ftlt_hibeta_psq, hibeta_basket, simple_hibeta): QQQ 반등 국면에서 하방 괴리가 축소되는지
  - WARMUP 신규 전략(dualmom_trend_ndx cum 0·vol 0 대기, hi52_mom_ndx z -2.14, lowvol_ndx, resid_mom_ndx) n=8: 초기 표본 노이즈로 보고 판단 보류
  - QQQ ±3% 급변일이 잦은 고변동 구간이 이어지는지
- 적용된 강등: 없음
- LLM 방출 요청(requests.jsonl · source=llm):
  - `audit` [low] buffer_hibeta — buffer_hibeta가 12-16에 DEMOTED에서 EVALUATING으로 복귀한 뒤 12-17에 다시 DEMOTED(z -2.12)로 돌아가 1세션 만에 상태가 왕복했다. 강등 임계 -2.0과 복귀 조건 사이의 히스테리시스 폭이 충분한지, 복귀 판정이 n·z 산식과 일치하는지 확인한다.
  - `investigate_divergence` [medium] hibeta_basket — 기존 고베타 묶음 조사에 병합한다. 12-17 기준 buffer_hibeta z -2.12, ftlt_hibeta z -2.63, ftlt_hibeta_psq z -2.24, hibeta_basket z -2.14로 QQQ +4.32% 급등일에 괴리가 축소됐다. 반등 국면에서 고베타 노출이 회복을 키우는지, 방어 신호 때문에 반등을 놓치는지 분해한다. 상관된 전략들을 독립 증거로 중복 계산하지 않는다.
  - `regime_note` [medium]  — 오늘 열린 QQQ +4.32% 급등 요청에 병합한다. 최근 ±3% 이상 급변일(11-05, 11-09, 11-20, 11-23, 12-10, 12-17)이 반복된다. retail 전략의 노출·현금 비중별 일간 손익을 대조해 고변동 구간 민감도를 기록하되, 레짐 전환이나 외부 원인을 단정하지 않는다.
- 에이전트 루프 킥: kicked (TossTrader-AgentLoop)
