---
title: 9주차 Session 2 (실습) - 네 가지 병목, 네 가지 처방
version: 0.3.0
updated: 2026-11-22
status: 검토용 초안
---

# 9주차 Session 2 (실습, 2시간): 네 가지 병목, 네 가지 처방

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md)

## 실습 개요

`logstat2.py`의 네 함수는 각각 다른 종류의 문제를 갖고 있다. 실습마다 도구 하나로 문제를 찾고, 기법 하나로 고치고, 다시 잰다. 마지막 실습에서는 "고칠 가치가 있는가"를 판단한다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 대상 함수 | 도구 | 기법 | 대응 이론 | 시간 |
|---|---|---|---|---|---|
| 준비 | 전체 | `measure.py` | | | 5분 |
| 실습 1 | `daily_latency` | line_profiler | 불필요한 일 없애기 | 1.1, 1.4 | 25분 |
| 실습 2 | `process_queue` | py-spy | 자료구조 교체 | 1.2, 1.4 | 20분 |
| 실습 3 | `error_rate` | tracemalloc | 제너레이터 | 1.3, 1.4 | 20분 |
| 실습 4 | `classify` | timeit | 캐싱, 그리고 판단 | 1.4, 1.5 | 20분 |
| 정리 | | | | | 10분 |

시간 값은 강사 기기의 예시다. 각자 잰 값을 쓴다.

## 준비 (5분)

```
labs/week09/starter/
├── logstat2.py         분석기 (개선 대상)
├── make_log.py         로그 생성기 (7주차와 같은 파일)
├── measure.py          함수별 시간 측정
├── lineprof.py         줄 단위 프로파일 (실습 1)
├── memcheck.py         메모리 최고치 측정 (실습 3)
└── test_logstat2.py    테스트 11개 (모두 통과)
```

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다. 필요한 도구(pytest 등)는 그때 모두 설치했다. 이번 주에 쓰는 line_profiler와 py-spy도 들어 있다.

```sh
cd labs/week09/starter
python -m pytest -q
python measure.py 40000
```

`measure.py`의 출력을 기준선 표에 옮긴다. 이 표는 실습마다 한 줄씩 갱신한다.

| 함수 | 기준선(초) | 개선 후(초) | 배수 | 아낀 시간(초) |
|---|---|---|---|---|
| `daily_latency` | | | | |
| `error_rate` | | | | |
| `process_queue` | | | | |
| `category_counts` | | | | |

예시 기준선: 0.196 / 0.029 / 1.753 / 0.036초.

**규칙**: 함수를 고칠 때마다 `python -m pytest -q`를 먼저 실행하고, `11 passed`일 때만 시간을 잰다.

---

## 실습 1. 줄 단위로 재기: daily_latency (25분)

### 이론 연결

- 1.1: 병목 함수 하나를 줄 단위로 재서 `% Time`이 큰 줄을 찾는다. `Hits`와 `Per Hit`로 횟수 문제인지 1회 비용 문제인지 구분한다.
- 1.4 기법 1: 하지 않아도 되는 일을 없앤다.

### 예제 설명

`daily_latency`는 날짜별 평균 응답 시간을 구한다. 7주차의 cProfile로는 "이 함수가 0.2초를 쓴다"까지만 알 수 있다. 본문 여섯 줄 중 어느 줄이 시간을 쓰는지 줄 단위 프로파일러로 확인한다.

### 코드 설명

```python
def daily_latency(records: list[Record]) -> dict[str, float]:
    totals: dict[str, int] = {}
    counts: dict[str, int] = {}
    for record in records:
        moment = datetime.strptime(record.timestamp, FORMAT)
        day = moment.strftime("%Y-%m-%d")
        totals[day] = totals.get(day, 0) + record.elapsed_ms
        counts[day] = counts.get(day, 0) + 1
    return {day: totals[day] / counts[day] for day in sorted(totals)}
```

- `totals`는 날짜별 응답 시간 합, `counts`는 날짜별 건수다. 마지막 줄에서 나눠 평균을 만든다.
- `record.timestamp`는 `"2026-03-01 10:15:01"` 같은 문자열이다.
- `datetime.strptime`은 문자열을 형식(`FORMAT`)에 맞춰 해석해 날짜·시각 객체를 만든다.
- `strftime("%Y-%m-%d")`는 그 객체에서 날짜 부분만 문자열로 다시 만든다. 결과는 `"2026-03-01"`이다.

`lineprof.py`는 이 함수 하나만 계측한다.

```python
records = parse(make_log(size))             # 계측 범위 밖
profiler = LineProfiler(daily_latency)      # 계측할 함수를 등록한다
profiler.runcall(daily_latency, records)    # 계측하면서 한 번 실행한다
profiler.print_stats()
```

### 따라 하기

1. 코드를 읽고 가장 느릴 것 같은 줄을 **먼저 적는다.**

2. 줄 단위 프로파일을 실행한다.

   ```sh
   python lineprof.py 40000
   ```

3. 반복문 안의 다섯 줄에 대해 표를 채운다.

   | 줄 | Hits | Per Hit | % Time |
   |---|---|---|---|
   | `for record in records:` | | | |
   | `moment = datetime.strptime(...)` | | | |
   | `day = moment.strftime(...)` | | | |
   | `totals[day] = ...` | | | |
   | `counts[day] = ...` | | | |

4. 출력 맨 위의 `Total time`을 적고, 준비 단계에서 잰 `daily_latency`의 기준선과 비교한다.

5. 가장 느린 줄이 하는 일이 꼭 필요한지 따진다. `record.timestamp`에서 날짜 문자열을 얻는 더 직접적인 방법으로 두 줄을 한 줄로 바꾼다. `FORMAT`과 `datetime` 가져오기가 더는 쓰이지 않으면 지운다.

6. 테스트를 실행하고, 통과하면 다시 잰다.

   ```sh
   python -m pytest -q
   python lineprof.py 40000
   python measure.py 40000
   ```

   기준선 표의 `daily_latency` 줄을 채운다.

### 확인

- 다섯 줄의 `Hits`는 거의 같다. 느린 줄은 횟수 때문에 느린가, 한 번이 비싸서 느린가?
- 4번에서 `Total time`이 기준선의 몇 배였는가? 이 차이는 어디서 오는가? 그렇다면 줄 단위 프로파일의 숫자 중 무엇을 믿어야 하는가?
- 고친 코드는 "타임스탬프의 앞 10글자가 날짜"라는 전제를 새로 갖는다. 이 전제가 깨지는 입력의 예를 들고, 그때 원래 코드와 고친 코드가 각각 어떻게 동작하는지 설명하라.
- 고친 뒤의 프로파일에서 가장 비율이 큰 줄은 무엇인가? 그 줄을 더 고쳐야 하는가?

---

## 실습 2. 실행 중인 프로그램 들여다보기: process_queue (20분)

### 이론 연결

- 1.2: 샘플링 프로파일러는 일정 간격으로 "지금 어느 줄인가"를 본다. 표본이 몰리는 곳이 병목이다.
- 1.4 기법 2: 연산에 맞는 자료구조를 고른다.

### 예제 설명

프로그램 전체(`python logstat2.py 40000`)를 실행하면 2초쯤 걸린다. 이번에는 함수를 미리 고르지 않고, 프로그램을 **수정 없이 그대로** 실행하면서 py-spy가 어디에 표본이 몰리는지 보게 한다. 오래 도는 프로그램을 조사할 때 쓰는 방식이다.

### 코드 설명

```python
def process_queue(records: list[Record]) -> int:
    queue = [(record, False) for record in records]
    processed = 0
    while queue:
        record, is_retry = queue.pop(0)
        processed += 1
        if record.status >= 500 and not is_retry:
            queue.append((record, True))
    return processed
```

- `queue`는 `(요청, 재시도 여부)` 쌍의 리스트다. 처음에는 모든 요청이 `False`로 들어 있다.
- `while queue:`는 큐가 빌 때까지 돈다. 매번 맨 앞의 것을 꺼내 처리 건수를 센다.
- 상태가 500 이상이고 아직 재시도하지 않은 요청은 `True`로 표시해 **맨 뒤에** 다시 넣는다. 그래서 오류 요청은 두 번 처리된다.
- 맨 앞에서 꺼내고(`pop(0)`) 맨 뒤에 넣는(`append`) 구조다.

### 따라 하기

1. py-spy로 프로그램 전체를 실행하며 기록한다.

   ```sh
   py-spy record -o profile.svg -- python logstat2.py 40000
   ```

   끝나면 `Samples: N`이 출력된다. 표본 수를 적는다.

2. `profile.svg`를 브라우저로 연다. 가장 넓은 칸의 함수 이름, 파일의 줄 번호, 비율(%)을 적는다.

3. 그 줄 번호를 `logstat2.py`에서 찾아 어떤 연산인지 확인한다.

4. 리스트를 `collections.deque`로 바꾼다. 맨 앞에서 꺼내는 메서드 이름이 달라진다는 점에 주의한다. 함수의 인자와 반환값은 그대로 둔다.

5. 테스트 후 다시 잰다.

   ```sh
   python -m pytest -q
   python measure.py 40000
   ```

   기준선 표의 `process_queue` 줄을 채운다.

6. 입력을 2배(80,000)로 늘려 고친 코드의 추세를 확인한다. 7주차의 판정 기준을 쓴다.

**py-spy가 권한 오류를 내는 경우**: macOS에서는 `sudo`가 필요하다. 권한을 얻을 수 없으면 `lineprof.py`에서 `daily_latency`를 `process_queue`로 바꿔(가져오기와 두 군데) 줄 단위 프로파일로 대신한다.

### 확인

- py-spy는 `process_queue`가 **몇 번** 호출되었는지, 그 줄이 몇 번 실행되었는지 알려 주는가?
- 리스트의 `pop(0)`은 왜 큐가 길수록 느린가? `pop()`(맨 뒤)은 왜 그렇지 않은가?
- 원래 코드의 증가 추세는 무엇이었겠는가? 80,000줄에서 원래 코드가 몇 초 걸릴지 계산해 보라(실행하지는 않는다).
- 실습 1에서는 프로그램을 고치는 계측 스크립트가 필요했고, 실습 2에서는 필요 없었다. 운영 중인 서버에서는 어느 방식이 쓸 만한가?

---

## 실습 3. 메모리 최고치 재기: error_rate (20분)

### 이론 연결

- 1.3: `tracemalloc`으로 실행 중 최고치(`peak`)를 잰다. 추적 시작 전에 만든 입력은 세지 않는다.
- 1.4 기법 5: 중간 목록을 만들지 않는다.

### 예제 설명

`error_rate`는 0.03초로 빠르다. 시간 기준으로는 고칠 이유가 없다. 그런데 이 함수가 돌려주는 것은 실수 하나다. 그 숫자 하나를 구하려고 메모리를 얼마나 쓰는지 재 본다. 로그가 수천만 줄이 되면 시간보다 메모리가 먼저 문제가 된다.

### 코드 설명

```python
def error_rate(lines: list[str]) -> float:
    records = parse(lines)
    errors = [record for record in records if record.status >= 500]
    return len(errors) / len(records)
```

- `parse(lines)`는 모든 줄을 `Record` 객체로 바꿔 **리스트 하나**에 담는다.
- 다음 줄은 그중 오류만 골라 **리스트를 하나 더** 만든다.
- 마지막 줄이 쓰는 것은 두 리스트의 **길이**뿐이다.

`memcheck.py`는 이 함수의 메모리 사용을 잰다.

```python
lines = make_log(size)                           # 추적 시작 전: 입력은 세지 않는다

tracemalloc.start()
result = error_rate(lines)
current, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
```

- `peak`는 `start()` 이후 가장 많이 할당되어 있던 순간의 양이다.
- `current`는 `error_rate`가 끝난 뒤에도 남아 있는 양이다. 함수가 리스트들을 놓았다면 0에 가깝다.

### 따라 하기

1. 최고치를 잰다.

   ```sh
   python memcheck.py 40000
   ```

   최고치와 "끝났을 때 남은 할당"을 적는다. 예시: 최고치 약 11,700 KiB, 남은 할당 0 KiB.

2. 입력을 2배로 늘려 다시 잰다. 최고치는 몇 배가 되는가?

   ```sh
   python memcheck.py 80000
   ```

3. 이 추세로 1,000만 줄의 최고치를 계산한다.

4. `logstat2.py`에 줄을 하나씩 `Record`로 만들어 내주는 제너레이터 `iter_records(lines)`를 추가한다. `parse`의 반복문 본문을 옮기되 `append` 대신 `yield`를 쓴다.

5. `error_rate`가 `iter_records`를 한 번 훑으면서 전체 건수와 오류 건수를 **세기만** 하도록 고친다. 리스트를 만들지 않는다.

6. 테스트 후 메모리와 시간을 모두 다시 잰다.

   ```sh
   python -m pytest -q
   python memcheck.py 40000
   python memcheck.py 80000
   python measure.py 40000
   ```

   기준선 표의 `error_rate` 줄을 채우고, 메모리 전후 값을 따로 적는다.

### 확인

- "끝났을 때 남은 할당"이 0에 가깝다. 이 함수의 메모리 사용은 보유인가 누수인가?
- 고친 뒤 입력을 2배로 늘렸을 때 최고치는 어떻게 변했는가? 고치기 전과 무엇이 다른가?
- 시간은 얼마나 줄었는가? 메모리와 시간 중 무엇이 개선되었는가? 이 실습에서 `measure.py`만 썼다면 어떤 결론을 내렸겠는가?
- `parse`는 고치지 않았다. `daily_latency`와 `process_queue`는 여전히 `Record` 리스트를 받는다. 이 함수들도 제너레이터를 받도록 바꿀 수 있는가? `process_queue`는 왜 어려운가?

---

## 실습 4. 캐싱, 그리고 고칠 가치 판단하기: classify (20분)

### 이론 연결

- 1.4 기법 4: 같은 인자로 같은 계산을 반복하면 결과를 기억해 둔다. 순수 함수, 반복되는 인자, 해시 가능한 인자가 조건이다.
- 1.5: 배수가 아니라 절대량으로 판단한다.

### 예제 설명

`category_counts`는 요청마다 `classify(path)`를 호출해 경로를 분류한다. 4만 건을 분류하지만 서로 다른 경로는 47가지뿐이다. 같은 경로에 대해 같은 규칙 검사를 수백 번씩 반복하는 셈이다. 캐시를 붙여 얼마나 빨라지는지 재고, 그 결과가 고칠 만한 것인지 판단한다.

### 코드 설명

```python
RULES = [
    (re.compile(r"^/admin(/.*)?$"), "관리"),
    ...
    (re.compile(r"^/item/\d+$"), "상품"),
]

def classify(path: str) -> str:
    for pattern, label in RULES:
        if pattern.match(path):
            return label
    return "기타"
```

- `RULES`는 `(정규식, 분류 이름)` 쌍 열 개다. 정규식은 모듈을 읽을 때 한 번만 컴파일된다(기법 3이 이미 적용되어 있다).
- `classify`는 규칙을 위에서부터 차례로 검사해 처음 맞는 규칙의 이름을 돌려준다.
- 가장 흔한 `/item/숫자` 규칙이 **맨 아래**에 있다. 상품 경로는 앞의 아홉 규칙에 모두 실패한 뒤에야 맞는다.
- 이 함수는 인자(문자열)만 보고 결과를 정한다. 외부 상태를 읽지 않는다.

### 따라 하기

1. 캐싱의 세 조건을 `classify`에 대해 하나씩 점검해 적는다(순수 함수인가, 인자가 반복되는가, 인자가 해시 가능한가).

2. `functools.lru_cache`를 가져와 `classify`에 붙인다. `maxsize`는 서로 다른 경로 수보다 넉넉하게 준다.

3. 테스트 후 다시 잰다.

   ```sh
   python -m pytest -q
   python measure.py 40000
   ```

   기준선 표의 `category_counts` 줄을 채운다. 표의 네 줄이 모두 채워졌다.

4. 캐시가 얼마나 적중했는지 본다.

   ```sh
   python -c "
   from logstat2 import category_counts, classify, parse
   from make_log import make_log
   category_counts(parse(make_log(40000)))
   print(classify.cache_info())"
   ```

   `hits`, `misses`, `currsize`를 적는다.

5. 기준선 표의 "아낀 시간"을 네 함수에 대해 비교하고, 각 개선이 전체(네 기준선의 합)에서 몇 %를 줄였는지 계산한다.

### 확인

- `category_counts`의 배수와 아낀 시간은 각각 얼마인가? 네 개선 중 배수가 가장 큰 것과 아낀 시간이 가장 큰 것은 같은가?
- 캐시 대신 `RULES`에서 상품 규칙을 맨 위로 올리는 방법도 있다. 이 방법은 결과를 바꿀 수 있는가? 어떤 경로에서 그런가?
- `classify`가 "관리자 설정에 따라 분류 규칙이 실행 중에 바뀔 수 있다"로 요구사항이 바뀌면 캐시는 어떤 문제를 일으키는가?
- 캐시를 붙인 뒤 테스트를 실행하면 테스트끼리 캐시를 공유한다. 6주차의 어떤 문제와 닮았는가?
- 여러분이 이 코드의 책임자라면 `classify`의 캐시를 남기겠는가, 되돌리겠는가? 근거를 숫자로 적어라.

---

## 정리와 제출 (10분)

1. 전체 테스트와 전체 실행 시간을 마지막으로 확인한다.

   ```sh
   python -m pytest -q
   python measure.py 40000
   ```

2. 다음을 제출한다.
   - 수정한 `logstat2.py`
   - 기준선 표(네 함수의 전후 시간, 배수, 아낀 시간)와 실습 3의 메모리 전후 값
   - 실습 1의 줄 단위 표, 실습 2의 py-spy 결과(가장 넓은 칸의 함수, 줄, 비율)
   - 네 개선 각각에 대해 "새로 생긴 전제나 대가" 한 줄씩
   - 실습 4의 판단(캐시를 남길지)과 근거
   - 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 측정 기록 | 30% | 네 함수의 전후 값이 같은 조건으로 측정되었고 메모리 값이 따로 있다 |
| 도구 사용 | 25% | 줄 단위 표와 py-spy 결과를 바르게 읽었다 |
| 수정 | 20% | 테스트 11개가 통과하고 각 함수에 기법 하나씩만 적용했다 |
| 대가와 판단 | 15% | 개선마다 대가가 적혀 있고, 실습 4의 판단에 숫자 근거가 있다 |
| 확인 질문 | 10% | |

### 더 해 보기

- `tracemalloc`의 스냅샷 비교(`take_snapshot`, `compare_to`)로 고치기 전 `error_rate`에서 메모리를 가장 많이 할당하는 줄을 찾는다.
- `lru_cache(maxsize=None)`을 사용자 ID를 인자로 받는 함수에 붙였다고 가정하고, 같은 작업을 다섯 번 반복하며 `current`가 어떻게 변하는지 실험한다. 보유인가 누수인가?

## 강사용 자료

예시 풀이와 기대 결과는 [`labs/week09/solution/`](../../labs/week09/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
