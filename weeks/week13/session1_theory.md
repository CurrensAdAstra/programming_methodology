---
title: 13주차 Session 1 (이론) - 구조 패턴: 어댑터, 데코레이터, 컴포지트, 퍼사드
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 13주차 Session 1 (이론, 2시간): 구조 패턴

[교재 안내](../../TEXTBOOKS.md) · [Session 2 (실습)](session2_lab.md) · [이전: 12주차](../week12/session1_theory.md) · [다음: 14주차](../week14/session1_theory.md)

## 이 세션에서 배우는 것

12주차는 객체를 누가 어떻게 만드는지 다루었다. 이번 주는 **만들어진 객체를 어떻게 이어 붙이는지** 다룬다. 구조 패턴은 모두 "감싸기"의 변형이다. 무엇을 감싸고, 감싼 결과가 어떤 약속을 지키는지가 패턴마다 다르다.

- 모양이 다른 외부 라이브러리를 어댑터로 우리 약속에 맞춘다
- 기존 클래스를 고치지 않고 데코레이터 패턴으로 기능(캐시, 기록)을 덧붙인다
- Python의 `@` 데코레이터를 직접 만들고, `functools.wraps`가 왜 필요한지 안다
- 한 사람과 여러 사람(그룹 안의 그룹)을 컴포지트로 똑같이 다룬다
- 여러 부품을 퍼사드 하나로 감추고, 최소 지식 원칙으로 의존을 줄인다

## 교재 범위

| 책 | 범위 | 이 세션에서 쓰는 내용 |
|---|---|---|
| HFDP (Head First Design Patterns 2판) | 7장 | 어댑터, 퍼사드, 최소 지식 원칙 |
| HFDP | 3장 | 데코레이터 패턴, 개방-폐쇄 원칙 |
| HFDP | 9장 후반부 | 컴포지트 |
| FP (Fluent Python 2판) | 9장 | 데코레이터와 클로저, `functools.wraps`, 매개변수가 있는 데코레이터 |
| CC (Code Complete 2판) | 8.4 | 추상화 수준에 맞는 예외 |

## 시간 배분 (100분)

| 구간 | 내용 | 시간 |
|---|---|---|
| 13.1 | 어댑터: 다른 모양을 우리 약속에 맞춘다 | 20분 |
| 13.2 | 데코레이터 패턴: 고치지 않고 기능을 덧붙인다 | 20분 |
| (쉬는 시간) | | |
| 13.3 | Python의 데코레이터 | 25분 |
| 13.4 | 컴포지트: 하나와 여럿을 똑같이 | 20분 |
| 13.5 | 퍼사드: 여러 부품에 입구 하나 | 15분 |

## 이 세션의 공통 예제

매일 아침 날씨와 그날 일정을 알려 주는 프로그램이다. 지금은 `main` 함수 하나가 모든 일을 한다.

```python
def main() -> None:
    weather_provider = LoggingProvider(KmaAdapter(KmaClient()))
    calendar = Calendar(SAMPLE_EVENTS)
    notifier = EmailNotifier("me@example.com")
    ...
    try:
        weather = weather_provider.current(city)
        weather_line = f"{city} {weather.temperature_c:.1f}도, 습도 {weather.humidity}%"
    except (ConnectionError, UnknownCityError):
        weather_line = f"{city} 날씨 정보를 가져오지 못했습니다"
    events = calendar.events_on(today)
    ...
    notifier.send(message)
```

```
[3월 2일 아침 알림] 서울 18.5도, 습도 60%
일정 2개: 09:00 프로그래밍 방법론, 14:00 팀 회의
```

날씨는 두 외부 서비스에서 가져올 수 있다. 두 서비스는 묻는 방법부터 다르다.

| | 기상청 클라이언트 | 해외 서비스 클라이언트 | 우리 약속(`WeatherProvider`) |
|---|---|---|---|
| 묻는 방법 | `get_observation("108")`: 관측소 번호 | `fetch("Seoul")`: 영문 도시 이름 | `current("서울")` |
| 결과 | `{"T1H": "18.5", "REH": "60"}`: 값이 문자열인 사전 | `OwmResponse(main_temp=291.75, main_humidity=61)` | `Weather("서울", 18.5, 60)` |
| 기온 단위 | 섭씨 | 켈빈 | 섭씨 |
| 모르는 도시 | `LookupError` | `OwmError` | `UnknownCityError` |

| 바라는 것 | 패턴 | 구간 |
|---|---|---|
| 두 서비스를 같은 방법으로 쓴다 | 어댑터 | 13.1 |
| 어느 서비스든 캐시와 기록을 붙인다 | 데코레이터 패턴 | 13.2 |
| 연결이 잠깐 끊기면 다시 시도한다 | Python 데코레이터 | 13.3 |
| 한 사람, 여러 사람, 그룹 안의 그룹에게 똑같이 보낸다 | 컴포지트 | 13.4 |
| 알림을 보내는 곳마다 부품 여섯 개를 알 필요가 없게 한다 | 퍼사드 | 13.5 |

---

## 13.1 어댑터: 다른 모양을 우리 약속에 맞춘다 (20분)

**핵심 질문**: 외부 라이브러리의 모양이 우리 약속과 다르면 누가 맞추는가?

### 문제

외부 라이브러리를 직접 부르면 그 라이브러리의 세부(관측소 번호, 켈빈, 문자열 값, 예외 종류)가 프로그램 곳곳으로 퍼진다. 서비스를 바꾸거나 하나를 더 쓰게 되면 퍼진 곳을 모두 고쳐야 한다. 그렇다고 외부 라이브러리를 우리에게 맞게 고칠 수도 없다.

### 해법

**어댑터**는 한 클래스의 인터페이스를 쓰는 쪽이 기대하는 다른 인터페이스로 바꾼다. HFDP 7장은 해외여행용 전원 어댑터에 비유한다. 벽의 콘센트(외부 라이브러리)도, 노트북의 플러그(우리 코드)도 그대로 두고 사이에 끼운다.

| 역할 | 실습에서 |
|---|---|
| 대상(target): 쓰는 쪽이 기대하는 약속 | `WeatherProvider` |
| 적응 대상(adaptee): 모양이 다른 기존 클래스 | `OwmClient` |
| 어댑터: 대상의 약속을 지키며 안에서 적응 대상을 부른다 | `OwmAdapter` |
| 클라이언트: 약속만 아는 쪽 | `MorningBriefing` |

```python
class OwmAdapter:
    CITY_NAMES = {"서울": "Seoul", "부산": "Busan", "대전": "Daejeon"}

    def __init__(self, client: OwmClient) -> None:
        self.client = client

    def current(self, city: str) -> Weather:
        try:
            name = self.CITY_NAMES[city]
        except KeyError:
            raise UnknownCityError(city) from None
        try:
            response = self.client.fetch(name)
        except OwmError as error:
            raise UnknownCityError(city) from error
        celsius = round(response.main_temp - ZERO_CELSIUS_IN_KELVIN, 1)
        return Weather(city=city, temperature_c=celsius, humidity=response.main_humidity)
```

### 어댑터가 바꾸는 네 가지

| 바꾸는 것 | 예 |
|---|---|
| 이름 | "서울" → "Seoul", `fetch` → `current` |
| 자료의 모양 | `OwmResponse` → `Weather` |
| 단위와 표현 | 켈빈 → 섭씨, 소수 첫째 자리 |
| 예외 | `OwmError` → `UnknownCityError` |

**단위와 표현.** `291.75 - 273.15`는 `18.6`이 아니라 `18.600000000000023`이다(부동소수점). 우리 쪽 표현(소수 첫째 자리)은 어댑터가 정해서 넘긴다. 반올림을 빠뜨리면 실습 테스트는 `temperature_c: 18.600000000000023 != 18.6`으로 실패한다.

**예외.** CC 8.4는 "추상화 수준에 맞는 예외를 던지라"고 한다(3주차). `OwmError`가 어댑터 밖으로 새면, 날씨 실패에 대비하는 쪽이 `owm_client`를 import해서 `OwmError`를 잡아야 한다. 외부 라이브러리에 대한 의존이 어댑터 밖으로 새는 것이다. 어댑터는 우리 쪽 예외로 바꾸어 던지고, `from error`로 원래 예외를 원인으로 남긴다. 그러면 오류 기록에 "The above exception was the direct cause of the following exception"과 함께 원래 예외가 나온다. `from error` 없이 `except` 블록 안에서 새 예외를 던지면 "During handling of the above exception, another exception occurred"가 나온다. 처리하다가 **실수로** 또 예외가 났다는 뜻이라 읽는 사람을 헷갈리게 한다.

### 객체 어댑터와 클래스 어댑터

HFDP 7장은 두 가지 어댑터를 구분한다. 객체 어댑터는 적응 대상을 필드로 갖고(합성) 부른다. 클래스 어댑터는 대상과 적응 대상을 둘 다 상속한다(다중 상속). Python은 다중 상속을 할 수 있지만 객체 어댑터를 주로 쓴다. 상속하면 적응 대상의 메서드(`fetch`)가 어댑터에 그대로 드러나서, 쓰는 쪽이 약속을 건너뛰고 그것을 부를 수 있기 때문이다(10주차의 "상속보다 합성").

### 11주차와의 연결

어댑터는 의존성 역전(11.4)을 외부 라이브러리에 적용한 것이다. 우리 코드는 우리 약속에만 의존하고, 외부 라이브러리에 의존하는 코드는 어댑터 한 곳에 모인다. 서비스를 바꾸면 어댑터 하나를 새로 쓴다. 테스트는 어댑터 대신 약속을 지키는 가짜를 넘긴다.

**교재**: HFDP 7장(어댑터), CC 8.4(추상화 수준에 맞는 예외)

**확인 질문**: `OwmAdapter`가 `OwmError`를 바꾸지 않고 그대로 내보낸다면, 날씨를 못 가져왔을 때 대비하는 코드는 어떤 예외들을 잡아야 하는가? 기상청 서비스를 하나 더 쓰면 그 목록은 어떻게 되는가?

---

## 13.2 데코레이터 패턴: 고치지 않고 기능을 덧붙인다 (20분)

**핵심 질문**: 어댑터 두 개를 고치지 않고 캐시와 기록을 더하려면 어떻게 하는가?

### 문제

날씨는 10분 안에 거의 바뀌지 않으니 같은 도시를 또 물으면 이전 결과를 쓰고 싶다(캐시). 요청과 응답도 기록하고 싶다. 방법을 생각해 보자.

- 어댑터마다 캐시와 기록 코드를 넣는다: 같은 코드가 두 어댑터에 들어가고, 어댑터가 "모양 바꾸기" 말고 다른 일까지 하게 된다(11.2 SRP).
- 하위 클래스를 만든다: `CachingKmaAdapter`, `CachingOwmAdapter`, `LoggingCachingKmaAdapter`, ... 기능의 조합마다 클래스가 하나씩 늘어난다. HFDP 3장의 커피 가게에서 음료와 첨가물의 조합마다 클래스를 만들다가 클래스가 폭발하는 장면과 같다.

### 해법

**데코레이터** 패턴은 객체를 같은 약속을 지키는 다른 객체로 감싸, 원래 객체를 고치지 않고 책임을 덧붙인다. 감싼 객체는 요청을 안쪽 객체에 넘기면서 그 앞뒤에 자기 일을 한다.

```python
class LoggingProvider:
    def __init__(self, inner: WeatherProvider) -> None:
        self.inner = inner

    def current(self, city: str) -> Weather:
        logger.info("날씨 요청: %s", city)
        weather = self.inner.current(city)
        logger.info("날씨 응답: %s %.1f도", city, weather.temperature_c)
        return weather


class CachingProvider:
    def __init__(self, inner: WeatherProvider, clock: Callable[[], float], ttl_seconds: float = 600) -> None:
        ...

    def current(self, city: str) -> Weather:
        now = self.clock()
        cached = self._cache.get(city)
        if cached is not None:
            fetched_at, weather = cached
            if now - fetched_at < self.ttl_seconds:
                return weather
        weather = self.inner.current(city)
        self._cache[city] = (now, weather)
        return weather
```

두 클래스 모두 `current`를 가지므로 `WeatherProvider`다. 그래서 몇 겹이든 감쌀 수 있고, 어느 어댑터든 감쌀 수 있다. 쓰는 쪽은 감싸였는지 모른다. 시계는 11주차처럼 주입한다. 실제로는 `time.monotonic`을, 테스트에서는 시각을 직접 옮기는 가짜 시계를 넘긴다.

```python
weather = CachingProvider(LoggingProvider(KmaAdapter(KmaClient())), clock=time.monotonic)
```

HFDP 3장은 이 패턴과 함께 **개방-폐쇄 원칙**을 처음 소개한다. 어댑터는 고치지 않고(닫힘), 감싸는 객체를 더해 기능을 늘린다(열림).

### 감싸는 순서가 동작을 바꾼다

같은 도시를 두 번 물을 때 기록되는 줄 수다(실습 2에서 확인한다).

| 조립 | 기록 줄 수 | 기록되는 것 |
|---|---|---|
| `LoggingProvider(CachingProvider(...))` | 4 | 모든 요청. 캐시로 답한 것도 기록된다 |
| `CachingProvider(LoggingProvider(...))` | 2 | 실제로 서비스까지 간 요청만 기록된다 |

어느 쪽이 맞는지는 무엇을 알고 싶은지에 달렸다. 순서는 조립하는 곳 한 곳에서 정한다.

### 표준 라이브러리 속 데코레이터 패턴

HFDP 3장은 Java의 입출력 클래스가 데코레이터 패턴으로 짜여 있다고 설명한다. Python의 `open()`도 같다.

```python
>>> f = open("grades.csv", encoding="utf-8")
>>> type(f).__name__, type(f.buffer).__name__, type(f.buffer.raw).__name__
('TextIOWrapper', 'BufferedReader', 'FileIO')
```

`FileIO`는 바이트를 읽고, `BufferedReader`는 그것을 감싸 한꺼번에 읽어 두며(버퍼), `TextIOWrapper`는 다시 그것을 감싸 바이트를 문자로 바꾸고 줄 단위로 읽게 해 준다.

### 치르는 것

- 작은 객체가 여러 겹 쌓여, 디버깅할 때 몇 겹을 따라 들어가야 한다.
- 감싸면 구체 클래스가 바뀐다. `isinstance(provider, KmaAdapter)`는 감싼 뒤에는 거짓이다. 구체 클래스를 묻는 코드가 있으면 깨진다.
- 약속에 메서드가 늘면 모든 데코레이터가 그 메서드를 넘겨주도록 고쳐야 한다. 약속을 작게 유지하는 것(11.4 ISP)이 여기서도 중요하다.

**교재**: HFDP 3장(데코레이터 패턴, 개방-폐쇄 원칙)

**확인 질문**: `CachingProvider(LoggingProvider(...))`에서 기록이 두 줄뿐인 이유를, 두 번째 요청이 어느 객체에서 멈추는지로 설명하라.

---

## 13.3 Python의 데코레이터 (25분)

**핵심 질문**: `@`는 무엇을 하고, 왜 `functools.wraps`를 붙이는가?

### `@`는 대입이다

```python
@timed
def load(path): ...
```

는 다음과 같다.

```python
def load(path): ...
load = timed(load)
```

데코레이터는 **함수를 받아 함수를 돌려주는 함수**다. `def` 문이 실행될 때, 곧 모듈을 import할 때 한 번 불린다(FP 9장). 호출할 때마다 불리는 것은 데코레이터가 돌려준 새 함수다.

```python
import functools
import time


def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"{func.__name__}: {time.perf_counter() - start:.3f}초")
    return wrapper
```

`wrapper`는 `timed`가 끝난 뒤에도 `func`를 기억한다. 바깥 함수의 변수를 기억하는 안쪽 함수를 **클로저**라고 한다.

### 매개변수가 있는 데코레이터

`@retry(times=3)`처럼 설정을 받으려면 한 겹이 더 필요하다.

| 단계 | 부르는 것 | 돌려받는 것 |
|---|---|---|
| 설정 | `retry(times=3)` | 데코레이터 `decorate` |
| 꾸미기(정의할 때) | `decorate(current)` | 새 함수 `wrapper` |
| 호출(쓸 때) | `wrapper(self, "서울")` | 원래 함수의 결과 |

```python
def retry(times, exceptions=(ConnectionError,)):
    if times < 1:
        raise ValueError(f"times는 1 이상이어야 합니다: {times}")

    def decorate(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    logger.warning("%s 실패(%d/%d): %s", func.__qualname__, attempt, times, error)
            return func(*args, **kwargs)  # 마지막 시도. 실패하면 예외가 그대로 나간다
        return wrapper

    return decorate
```

마지막 시도를 반복문 밖에 둔 이유: 반복문 안에서 모든 시도를 하면, 마지막 실패 뒤에 무엇을 할지(예외를 다시 던질지) 따로 처리해야 한다. 밖에 두면 마지막 시도의 예외가 저절로 바깥에 나간다.

실습 코드에는 `ParamSpec`을 쓴 타입 힌트가 붙어 있다. 감싼 함수의 매개변수 타입을 그대로 이어받아, 꾸민 뒤에도 mypy가 호출을 검사할 수 있게 한다.

### `functools.wraps`

`wraps(func)`는 `wrapper`에 원래 함수의 `__name__`, `__qualname__`, `__doc__`, `__module__`을 옮겨 적고, 원래 함수를 `__wrapped__`에 남긴다. 빠뜨리면 꾸민 함수가 모두 `wrapper`라는 이름을 갖게 되어 오류 기록, `help()`, 프로파일러(7주차) 결과에서 어느 함수인지 알 수 없다. 실습에서 `wraps`를 빼면 이 테스트가 실패한다.

```
E       AssertionError: assert 'wrapper' == 'fetch'
```

### 언제 다시 시도하는가

- **잠깐 뒤에는 성공할 수 있는 오류**에만 쓴다. 연결 끊김(`ConnectionError`)은 그렇지만, 잘못된 값(`ValueError`)은 몇 번을 다시 해도 같다. 결함을 다시 시도하면 실패가 세 배 늦게 드러날 뿐이다.
- 같은 일을 두 번 하면 결과가 달라지는 작업(결제, 메일 보내기)은 다시 시도하면 두 번 일어날 수 있다. 날씨 조회처럼 몇 번 해도 같은 작업에만 붙인다.
- 실제로는 시도 사이에 잠시 기다리고, 기다리는 시간을 점점 늘린다. 실습은 테스트를 빠르게 하려고 기다리지 않는다. 기다려야 한다면 시계처럼 대기 함수를 주입한다(11주차).

### 데코레이터 패턴과 Python 데코레이터

이름은 같지만 다른 것이다. 공통점은 원래 것을 고치지 않고 앞뒤에 일을 더한다는 것뿐이다.

| | 데코레이터 패턴(13.2) | Python 데코레이터(13.3) |
|---|---|---|
| 감싸는 것 | 객체 | 함수(또는 클래스) |
| 언제 감싸는가 | 조립할 때. 조합과 순서를 바꿀 수 있다 | 정의할 때. `@`를 붙이면 보통 고정된다 |
| 지키는 약속 | 감싼 객체와 같은 인터페이스 | 감싼 함수와 같은 호출 방법 |
| 예 | `CachingProvider(LoggingProvider(...))` | `@retry(times=3)`, `@functools.cache` |

지금까지 쓴 데코레이터도 다시 보자. `@pytest.fixture`, `@pytest.mark.parametrize`(4주차), `@functools.lru_cache`(9주차), `@dataclass`, `@property`(10주차), `@register`(12주차).

**교재**: FP 9장(데코레이터와 클로저)

**확인 질문**: `@retry(times=3)`를 붙인 `KmaAdapter.current`가 세 번 모두 실패하면 기록에 무엇이 남고, 바깥에는 어떤 예외가 나가는가? 경고는 몇 줄인가?

---

## 13.4 컴포지트: 하나와 여럿을 똑같이 (20분)

**핵심 질문**: 한 사람에게 보내는 코드와 그룹, 그룹 안의 그룹에게 보내는 코드를 따로 써야 하는가?

### 문제

알림을 받는 쪽은 이메일 한 곳일 수도, 이메일과 문자 둘일 수도, "개발팀"처럼 그룹일 수도, 그룹 안에 "백엔드" 같은 하위 그룹이 있을 수도 있다. 보내는 쪽이 이 구조를 알아야 한다면 보내는 곳마다 "목록이면 하나씩, 그 안에 목록이 있으면 다시 하나씩"을 써야 한다.

### 해법

**컴포지트** 패턴은 객체를 트리로 구성해 부분과 전체를 나타내고, 쓰는 쪽이 낱개와 묶음을 똑같이 다루게 한다. HFDP 9장에서는 식당 메뉴 안에 메뉴 항목과 하위 메뉴(디저트 메뉴)가 함께 들어 있다.

| 역할 | 실습에서 |
|---|---|
| 구성 요소: 낱개와 묶음이 함께 지키는 약속 | `Notifier`(`send`, `count`) |
| 잎: 더 나뉘지 않는 낱개 | `EmailNotifier`, `SmsNotifier` |
| 복합체: 구성 요소들을 담고, 받은 요청을 그들에게 넘기는 묶음 | `NotifierGroup` |

```python
class NotifierGroup:
    def __init__(self, name: str, members: Iterable[Notifier] = ()) -> None:
        self.name = name
        self.members: list[Notifier] = list(members)

    def send(self, message: str) -> None:
        for member in self.members:
            member.send(message)

    def count(self) -> int:
        return sum(member.count() for member in self.members)
```

```
개발팀 (NotifierGroup)
├── kim@example.com (EmailNotifier)
└── 백엔드 (NotifierGroup)
    ├── lee@example.com (EmailNotifier)
    └── 010-3333-4444 (SmsNotifier)
```

`개발팀.send("배포 시작")`은 세 사람에게 가고, `개발팀.count()`는 3이다. 구성원이 그룹이면 그 그룹이 다시 자기 구성원에게 넘긴다. 재귀는 잎에서 멈춘다. `NotifierGroup`은 구성원이 잎인지 그룹인지 묻지 않는다.

`NotifierGroup`도 `Notifier`이므로 발송기 하나를 받도록 만든 코드에 그대로 넘길 수 있다. 11주차 실습의 "더 해 보기"(주문 확인을 메일과 문자로 함께 보내기)도 같은 방법으로 풀린다. `Mailer` 약속을 지키는 묶음을 만들어 넘기면 `OrderService`는 고치지 않는다.

### 투명성과 안전성

구성원을 더하는 `add`를 공통 약속에 넣을 것인가?

| 선택 | 장점 | 단점 |
|---|---|---|
| 공통 약속에 넣는다(투명성) | 쓰는 쪽이 잎과 그룹을 완전히 똑같이 다룬다 | 잎의 `add`는 의미가 없어 예외를 던져야 한다 |
| 그룹에만 둔다(안전성) | 잎에 `add`를 부르는 실수를 mypy가 막는다 | 구성원을 더하는 쪽은 그룹인지 알아야 한다 |

HFDP 9장은 메뉴 예제에서 투명성을 택하고, 이것이 한 클래스가 두 가지 역할(트리 관리와 항목의 일)을 맡게 하는 대가라고 설명한다. 실습은 안전성을 택했다.

### 주의할 점

- **순환**: 그룹이 자기 자신을(직접 또는 다른 그룹을 거쳐) 구성원으로 가지면 `send`가 끝나지 않고 `RecursionError`가 난다.
- **중복**: 한 사람이 두 그룹에 모두 들어 있으면, 두 그룹을 묶은 그룹에 보낼 때 그 사람은 두 번 받는다.

Python에서 흔히 보는 트리도 같은 모양이다. 폴더 안에 파일과 폴더가 있고, 폴더의 크기는 그 안의 크기를 모두 더한 것이다.

**교재**: HFDP 9장 후반부(컴포지트)

**확인 질문**: 위의 중복 문제를 막으려면 `send`를 어떻게 바꾸어야 하는가? 그렇게 바꾸면 잎과 그룹이 "똑같이" 다루어진다는 성질은 유지되는가?

---

## 13.5 퍼사드: 여러 부품에 입구 하나 (15분)

**핵심 질문**: 아침 알림 하나를 보내는 데 부품 여섯 개를 알아야 하는가?

### 문제

지금의 `main`은 날씨 제공자, 일정, 발송기를 알고, 부르는 순서와 날씨를 못 가져왔을 때의 처리, 메시지 모양까지 안다. 알림을 보내는 곳이 늘면(웹 화면의 "지금 보내기" 버튼, 매시간 알림, 테스트) 이 모든 지식이 그대로 복사된다.

### 해법

**퍼사드**는 여러 부품(서브시스템)에 대해 단순한 입구 하나를 둔다. HFDP 7장의 홈시어터 예에서 영화를 보려면 조명을 낮추고, 스크린을 내리고, 프로젝터와 앰프를 켜고 입력을 맞추고, 팝콘 기계를 켜야 한다. 퍼사드는 이것을 `watch_movie()` 하나로 묶는다.

```python
class MorningBriefing:
    def __init__(self, weather: WeatherProvider, calendar: Calendar, notifier: Notifier, city: str) -> None:
        ...

    def send(self, day: date) -> str:
        message = f"[{day.month}월 {day.day}일 아침 알림] {self._weather_line()}\n{self._event_line(day)}"
        self.notifier.send(message)
        return message
```

쓰는 쪽은 `briefing.send(date.today())`만 안다. 날씨를 못 가져왔을 때의 정책도 퍼사드 한 곳에 있다. 퍼사드는 부품을 숨겨 잠그지 않는다. 부품을 직접 써야 하는 쪽은 여전히 쓸 수 있다.

### 조립과 퍼사드는 다르다

퍼사드는 부품을 **만들지 않고 받는다**. 부품을 만들어 조립하는 일은 조립 지점(11주차)인 `build_briefing()`이 한다. 그래서 테스트는 가짜 날씨 제공자를 넘겨 "날씨를 못 가져와도 알림은 간다"를 시험할 수 있다.

### 최소 지식 원칙

HFDP 7장은 퍼사드와 함께 **최소 지식 원칙**(데메테르 법칙)을 소개한다. 메서드 안에서는 가까운 친구의 메서드만 부른다. 가까운 친구는 자기 자신, 매개변수로 받은 객체, 자기가 만든 객체, 자기 필드다.

```python
# 나쁜 예: 남의 내부를 따라 들어간다
briefing.weather.inner.client.get_observation("108")
```

이런 줄은 중간에 있는 객체들의 구조가 바뀌면 모두 깨진다. 퍼사드는 쓰는 쪽이 알아야 할 친구를 하나로 줄인다.

### 세 패턴 비교

| 패턴 | 의도 | 감싼 뒤의 인터페이스 |
|---|---|---|
| 어댑터 | 모양이 다른 것을 우리 약속에 맞춘다 | 바뀐다 |
| 데코레이터 | 같은 약속을 지키며 기능을 더한다 | 그대로 |
| 퍼사드 | 여러 부품에 단순한 입구 하나를 둔다 | 단순해진다 |

Python 표준 라이브러리의 `subprocess.run`은 하위 프로세스를 다루는 `Popen`에 대한 퍼사드에 가깝다. 대부분은 `run`으로 충분하고, 복잡한 일에는 여전히 `Popen`을 직접 쓸 수 있다.

### 치르는 것

퍼사드에 기능을 계속 붙이면 모든 것을 아는 큰 클래스가 된다(11.2). 퍼사드는 얇게 유지한다. 일은 부품에 맡기고, 퍼사드는 순서와 정책만 가진다. 쓰임새가 다르면 퍼사드를 나눈다.

**교재**: HFDP 7장(퍼사드, 최소 지식 원칙)

**확인 질문**: `MorningBriefing`이 생성자에서 부품을 직접 만든다면(`self.weather = KmaAdapter(KmaClient())`) 무엇이 어려워지는가? 실습의 테스트 중 어느 것을 쓸 수 없게 되는가?

---

## 정리

| 구간 | 한 문장 요약 | Session 2에서 하는 일 |
|---|---|---|
| 13.1 | 어댑터가 이름, 모양, 단위, 예외를 바꾸고, 외부 의존을 한곳에 가둔다 | 실습 1: 해외 서비스 어댑터 |
| 13.2 | 같은 약속을 지키는 객체로 감싸 기능을 더한다. 순서가 동작을 바꾼다 | 실습 2: 캐시 제공자 |
| 13.3 | 데코레이터는 함수를 받아 함수를 돌려준다. `wraps`로 이름을 지킨다 | 실습 2: `@retry` |
| 13.4 | 잎과 묶음이 같은 약속을 지키면 쓰는 쪽은 트리를 몰라도 된다 | 실습 3: 발송기 그룹 |
| 13.5 | 여러 부품에 입구 하나. 퍼사드는 부품을 만들지 않고 받는다 | 실습 4: 아침 알림 퍼사드 |

## 읽을거리

- HFDP 7장. 이번 주 필수(어댑터, 퍼사드).
- HFDP 3장. 필수.
- HFDP 9장 후반부(컴포지트). 선택. 앞부분의 반복자(iterator)는 Python의 `for`와 제너레이터로 이미 익숙한 내용이다.
- FP 9장. 선택. 데코레이터를 처음 만들어 보는 학생에게 권한다.
