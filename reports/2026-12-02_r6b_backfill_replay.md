# R6-b: 정체 22종목 백필 후 hibeta 6종 재생 (2026-12-02)

- 스크립트: `experiments/2026-12-02_r6b_backfill_replay.py` (`.venv/bin/python experiments/2026-12-02_r6b_backfill_replay.py`)
- 결과: `reports/2026-12-02_r6b_backfill_replay_results.json`
- 요청: `data/loop/requests.jsonl` 40행(type=replay, R6-b), 결정 `docs/loop/decisions/2026-12-01.md` D3
- 유형: 진단(장부 재생). 전략 실험이 아니므로 원장 append와 홀드아웃은 없다. 파라미터 변경도 없다.

## 사전등록 (실행 전에 고정, decider 2026-12-01 D3 그대로)

- **가설**: 실운영 `92b7164`의 갱신 40개 상한 때문에 hibeta 6종은 09-28..11-30 동안 캐시 46개 중 신선한 24개에서만 골랐다. 이 절단이 바스켓 구성과 z에 준 영향은 작다(09-22 프록시 겹침 9/10).
- **데이터**
  - 실운영 캐시(`~/github/toss-trader/data/_hist_cache`)에서 필요한 심볼 파일만 임시 디렉터리로 **복사**한다. 실운영 캐시는 읽기만 한다.
  - 사본 2벌을 쓴다. (a) `stale`: 복사 그대로(장부와 같은 24/46 실효 유니버스), (b) `backfill`: 정체 22개(ABNB ALB ANET APP AXON CCL CRM CRWD DDOG DELL FSLR FTNT HOOD INTU NET NOW PANW PLTR PYPL SNOW UBER WDAY)를 Yahoo 전체 재페치(`histdata.fetch_symbol(force=True, prefer="yahoo")`, 1.6s 간격)로 교체한다.
  - 페치가 실패하면 BLOCKED로 보고한다. 데이터를 만들어 넣지 않는다.
  - 두 사본 모두 2026-11-30 이후 봉은 잘라낸다.
- **재생**: main 로직(`src/toss_trader/paperlab_strategies/`, `PaperLab.run`)을 그대로 쓴다. 2026-09-28 시작 fresh state, 단위장부 $1,000. 비용은 엔진 기본 `TossFeeSchedule`(매수 ≤$10 무료, 매도 SEC/TAF 최소 $0.01)로 장부와 같다. FX 0.05%는 USD 단위장부에 들어가지 않으므로 장부·재생 모두 미적용이다(동일 조건).
- **z**: `scripts/loop/daily_decision.compute_metrics`를 쓴다. 기대치는 `docs/loop/backtest_expectations.json`, QQQ 기준선은 장부 `qqq_bh` 곡선이다. 모두 ≤11-30으로 자른다.
- **바스켓 겹침**: 월초 3회(09-28, 10-01, 11-02)에 전략 상태의 바스켓(hibeta_basket=`last_weights`, 나머지=`hib_basket`)을 본다. backfill 재생 바스켓과 장부 바스켓의 교집합 크기(/10)를 센다.
  - 장부 바스켓은 장부 상태에 월별 이력이 없어서 `stale` 사본 재생 바스켓으로 대신한다. 이 대리값은 장부 체결(월초 다음 세션 unit 보유 종목)과 일치하는지 검증해서 함께 보고한다.
- **Δz** = z(backfill 재생) − z(장부). 보조 분해로 z(backfill) − z(stale 재생)(순수 유니버스 효과)와 z(stale 재생) − z(장부)(장부 아티팩트)를 같이 적는다. 판정에는 쓰지 않는다.
- **판정 규칙(임계값 불변)**: 6종 × 3회 겹침이 모두 ≥8/10 **이고** 6종 |Δz|가 모두 <0.5이면 **"영향 작음" 확정**. 하나라도 어기면 **"R3 결론 재개"**.
- **평탄성 이웃**: 해당 없음(파라미터 탐색이 없는 재생 진단).
- **생존편향**: 포워드 장부 재생이라 해당 없음. 후보 목록은 실운영과 같은 `HIBETA_CANDIDATES ∩ 캐시`(46개)다.

<!-- RESULTS_BELOW -->

## 결과 (실행 2026-12-03 06:30 KST) — **BLOCKED**

**판정: BLOCKED(데이터 없음).** "영향 작음 확정"도 "R3 결론 재개"도 내리지 않는다. 사전등록 규칙과 임계값은 바꾸지 않았다.

### 무엇이 막혔나

- 정체 22종목의 전체 재페치가 **22/22 모두 실패**했다. 세 소스가 다 거부했다.
  - Yahoo: HTTP 429 Too Many Requests. 백오프와 재시도 후에도 같았다(종목당 약 33초).
  - Nasdaq: HTTP 403 Forbidden.
  - Stooq: CSV 대신 JavaScript 확인 페이지를 돌려줬다(`unexpected response (not CSV)`).
- 단발 탐침(ABNB)으로도 같은 결과가 재현됐다. 일시적인 한 번의 실패가 아니다.
- 사전등록대로 데이터를 만들어 넣지 않았다. 재생(stale/backfill), 겹침, Δz, 프록시 검증은 **실행하지 않았다.** 스크립트는 페치 검사에서 멈춘다(`main()`의 `bad` 분기).

### 확인된 사실 (페치와 무관)

- 실운영 캐시의 정체 22종목은 지금도 `fetched` 2026-09-23 그대로다. 예: ABNB, CRM, PLTR, HOOD, WDAY.
- 반면 신선 종목(QQQ, NVDA, AMD, MU)은 2026-12-02에 갱신됐다.
- 즉 R6 결함 상태가 그대로 남아 있다. 12-01의 월중 재선택 가드는 보유 종목만 다루므로 후보 유니버스 정체는 고치지 못한다.
- 임시 사본은 `$TMPDIR/toss_r6b_cache/{stale,backfill}`에 58개 심볼이다. 실운영 캐시와 장부는 읽기만 했다.

### 산출물

- `reports/2026-12-02_r6b_backfill_replay_results.json`: `verdict="BLOCKED"`, 종목별 오류 원문(`fetch`, `blocked`).

### 다음 시도 (12-16 마감 전)

- 같은 스크립트를 그대로 다시 실행한다. Yahoo 429가 풀린 시간대를 고른다. 사전등록은 바꾸지 않는다.
- 실패 기록이 남아 있으므로 `--no-fetch`는 쓰지 않는다. 그 옵션은 BLOCKED 기록을 재사용한다.
- 소스를 Toss 일봉 등으로 바꾸려면 사전등록 변경이다. decider 결정이 필요하다. 또 `fetch_toss_recent`는 최근 창만 주므로 09-23..11-30 전체를 채우는지 먼저 확인해야 한다.
- 실운영 측 근본 조치도 남아 있다. 별도 단계 F15 유니버스 갱신으로 정체 22종목을 채워야 한다. 이번 결과는 그 단계도 같은 소스 차단에 막혔을 가능성을 시사한다(미확인).

## 재시도 #1/3 (2026-12-05 06:29 KST = 12-04 16:29 ET, 미국 장 마감 후) — **BLOCKED**

일정은 12-03 D4(a)와 12-04 D4를 따른다(12-05, 12-08, 12-10, 마감 12-16). 사전등록, 판정 규칙, 임계값은 바꾸지 않았다.

- **절차**: 먼저 소스 탐침을 가볍게 돌렸다(`experiments/2026-12-05_r6b_source_probe.py`). 정체 2종목(ABNB, CRM)에 최근 40일 일봉을 요청하고 상태 코드만 기록했다. 데이터는 저장하지 않았다. Yahoo가 막혀 있으면 22종목 전체 재페치는 종목당 약 33초씩 429 백오프만 반복하고, 새 정보 없이 Yahoo 차단만 길어질 수 있다. 그래서 사전등록 스크립트는 실행하지 않았다. `--no-fetch`도 쓰지 않았다.
- **소스별 결과**

| 소스 | 대상 | 결과 |
|---|---|---|
| Yahoo `query1` | ABNB, CRM | HTTP 429 |
| Yahoo `query2` | ABNB, CRM | HTTP 429 |
| Nasdaq | ABNB | HTTP 403 |
| Stooq | ABNB | HTTP 200이지만 CSV가 아님(JS 확인 페이지, 12-03과 같음) |

- **결과: BLOCKED(재시도 1/3).** 재생, 겹침, Δz는 실행하지 않았다. 결과는 하나도 보지 않았다.
- **하지 않은 것**: 소스 대체(토스 일봉 A-R6b-1, Tiingo)는 하지 않았다. TossClient 생성과 토큰 발급도 하지 않았다. 실운영 토큰이 폐기될 수 있고, U12는 사용자 결정 대기 중이다. `results.json`도 덮어쓰지 않았다. 12-03 BLOCKED 기록이 그대로 남아 있다.
- **다음 재시도**: 12-08(#2), 미국 장외 시간대에 한다. 이번 시도와 24시간 이상 간격을 둔다. 순서는 같다. 탐침을 먼저 돌리고, Yahoo가 200 JSON을 주면 `.venv/bin/python experiments/2026-12-02_r6b_backfill_replay.py`를 그대로 실행한다.
- **마감 경로**: 12-10(#3)까지 Yahoo가 막히고 U12도 풀리지 않으면 A-R6b-1을 실행할 수 없다. 그 경우 R6-b는 12-03 D4(c)에 따라 BLOCKED로 마감한다.

## 재시도 #2/3 (2026-12-08 06:28 KST = 12-07 16:28 ET, 미국 장 마감 후) — **BLOCKED**

#1과 같은 절차다(탐침 먼저, 상태 코드만 기록, 데이터 저장 없음). #1과 약 72시간 간격이다. 사전등록, 판정 규칙, 임계값은 바꾸지 않았다.

| 소스 | 대상 | 결과 |
|---|---|---|
| Yahoo `query1` | ABNB, CRM | HTTP 429 |
| Yahoo `query2` | ABNB, CRM | HTTP 429 |
| Nasdaq | ABNB | HTTP 403 |
| Stooq | ABNB | HTTP 200이지만 CSV가 아님 |

- **결과: BLOCKED(재시도 2/3).** 사전등록 스크립트는 실행하지 않았고 결과도 보지 않았다. 소스 대체와 토큰 발급도 하지 않았다(U12 대기).
- 차단이 12-03부터 12-08까지 5일째 같은 양상이다. 일시적 레이트리밋보다는 이 머신(IP) 단위의 지속 차단으로 보는 편이 맞다(추정).
- **다음**: 12-10(#3)이 마지막 시도다. 그때도 막히고 U12가 풀리지 않으면 R6-b를 BLOCKED로 마감한다.

## 마감 (2026-12-15 루프 사이클) — **BLOCKED 마감**

- 근거: `docs/loop/decisions/2026-12-15.md` D4. 12-11·12-12 메모 D6의 조건("12-15 사이클에 U12·M6이 모두 풀리면 #3 실행, 하나라도 남으면 BLOCKED 마감")에서 M6(루프 세션 python 실행)이 풀리지 않았고, U12(토스 일봉 경로)도 사용자 결정 기록이 없다.
- 재시도 #3은 실행하지 않았다. 사전등록 스크립트를 돌리지 않았고 결과도 보지 않았다. `results.json`은 12-03 BLOCKED 기록 그대로다.
- **판정: BLOCKED(결과 없음).** PASS도 FAIL도 아니며 편입 근거로 쓰지 않는다.
- 다시 열려면 U12와 M6이 둘 다 풀린 뒤 **새 사전등록**으로 시작한다. 이 절은 고쳐 쓰지 않는다.
