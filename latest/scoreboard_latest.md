# 매일 자동 스코어보드

- 생성: `2026-12-17T06:25:14+09:00`  ·  모드: **live(실시세)**  ·  ET 세션: `2026-12-16T21:25+00:00`
- 읽기 전용 · 주문 없음 · 멱등(같은 날 여러 번 실행해도 이력 중복 없음).
- 단계: ok 11 / 실패 1 / 스킵 0.
- 변경 이력: `2026-12-17T06:25:14+09:00 | steps ok=11/실패=1/스킵=0 | books=6 | shadow_trades=832 | mode=live(실시세)`

## 단계 상태

| 단계 | 상태 | 소요 | 비고 |
|---|---|---:|---|
| intraday_collect | ❌ failed | 18.1s | rc=1: {"summary": {"SPY_1m": {"error": "SPY 1m: 모든 소스 실패 → yahoo 429: SPY 1m | nasdaq: HTTPError: HTTP Error 403: Forbidden"}, "SPY_5m": {"error": "SPY 5m: 모든 소스 실패 → nasdaq: HTTPError: HTTP Error 403: Forbidden"}, "QQQ_1m": {"error": "QQQ 1m: 모든 소스 실패 → nasdaq: HTTPError: HTTP Error 403: Forbidden"}, "QQ |
| intraday_shadow | ✅ ok | 2.4s |  |
| refresh_closes | ✅ ok | 36.4s |  |
| forward_paper | ✅ ok | 3.6s |  |
| forward_lifecycle | ✅ ok | 1.5s |  |
| dca_plan | ✅ ok | 1.6s |  |
| tax_report | ✅ ok | 1.8s |  |
| paperlab_universe_refresh | ✅ ok | 300.9s |  |
| paperlab | ✅ ok | 73.1s |  |
| daily_decision | ✅ ok | 0.9s |  |
| llm_judge | ✅ ok | 32.3s |  |
| market_judge | ✅ ok | 107.6s |  |

## 포워드 페이퍼 (장부별 지분·낙폭, 시작 이후)

| 장부 | 소스 | 지분 | 납입 | Money Return | 최대낙폭(원지분) | 스냅샷 |
|---|---|---:|---:|---:|---:|---:|
| B0 Lump-sum ETF (QQQ60/SCHD25/GLD15) | live | $88.20 | $100.00 | -11.80% | -12.62% | 90 |
| B1 Dual momentum → IEF | live | $84.81 | $100.00 | -15.19% | -16.76% | 90 |
| 200d regime filter → IEF | live | $87.33 | $100.00 | -12.67% | -18.57% | 90 |
| SMA 20/60 trend top3 | live | $90.19 | $100.00 | -9.81% | -9.21% | 90 |
| Lifecycle sleeve (QQQ/QLD) | live | $156.66 | $205.00 | -23.58% | -21.55% | 90 |
| DCA-QQQ (lifecycle benchmark) | live | $181.46 | $205.00 | -11.48% | -10.90% | 90 |

## 인트라데이 섀도 (규칙별, 포지션 $30)

- 누적 가상 트레이드 832건 · 세션 날짜 30개 (2026-09-28~2026-11-09).

| 규칙 | n | 평균 net bps | t-stat | 상태 |
|---|---:|---:|---:|---|
| ORB-5 (QQQ/TQQQ) | 46 | -62.07 | -3.98 | 수집 중 (n<200) |
| ORB-15 (QQQ/TQQQ) | 44 | -64.29 | -3.41 | 수집 중 (n<200) |
| Intraday momentum (QQQ/TQQQ) | 26 | -62.43 | -6.13 | 수집 중 (n<200) |
| ORB-5 (movers) | 363 | 158.96 | 1.45 | 기각 |
| ORB-15 (movers) | 319 | 144.42 | 1.66 | 기각 |
| Gap-and-go (movers) | 3 | -179.09 | -1.79 | 수집 중 (n<200) |

## 오늘의 DCA 플랜 (dry-run, 주문 없음)

- 계좌 1 | 매수가능 ₩0 (= $0.00 @ 1357.95) | 보유평가 $0.00
- 적립 매수 플랜 (목표배분 {'QQQ': 0.6, 'SCHD': 0.25, 'GLD': 0.15}): 없음

## 양도세 (YTD)

- 실현손익(YTD, 통산) : ₩0  → 예상세액 ₩0 (공제 ₩2,500,000 반영)
- 남은 기본공제        : ₩2,500,000
- 보유 미실현손익(원화, 현재 환율 1,358):
- 합계                                 미실현 ₩0
- 하베스팅 플랜:
- 하베스팅 없음 — 실현할 미실현 이익 없음(모두 손실이거나 보유 없음)

## 주의

- 최대낙폭은 **원지분(raw equity)** peak-to-trough 이며 납입흐름 미보정(장부별 상세 TWR/MDD는 각 스크립트 리포트 참조).
- 인트라데이 상태는 필요조건 스크린(n≥200 且 t≥3). 최종 검증은 마이크로구조+포워드(spec §8.3).
- 이 작업은 읽기 전용이며 실주문을 만들지 않는다.
