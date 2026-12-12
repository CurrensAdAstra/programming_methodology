---
title: 13주차 Session 2 (실습) - 아침 알림 프로그램에 구조 패턴 적용하기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 13주차 Session 2 (실습, 2시간): 아침 알림 프로그램에 구조 패턴 적용하기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md) · [팀 프로젝트 안내](../../PROJECT.md)

## 실습 개요

아침 알림 프로그램을 네 단계로 고친다. 두 번째 날씨 서비스를 어댑터로 붙이고(실습 1), 캐시와 재시도를 감싸서 더하고(실습 2), 받는 사람을 그룹으로 묶고(실습 3), 마지막으로 알림을 보내는 일을 퍼사드 하나로 모은다(실습 4). 외부 서비스를 흉내 낸 `kma_client.py`, `owm_client.py`는 네트워크 없이 정해진 값을 돌려준다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 통과시킬 테스트 | 시간 |
|---|---|---|---|---|
| 준비 | 파일 확인, 처음 상태 | | | 5분 |
| 실습 1 | 해외 날씨 서비스 어댑터 | 13.1 | `test_adapters.py` (8개) | 20분 |
| 실습 2 | 캐시 제공자와 `@retry` | 13.2, 13.3 | `test_providers.py` (12개) | 30분 |
| 실습 3 | 발송기 그룹 | 13.4 | `test_notifiers.py` (5개) | 15분 |
| 실습 4 | 아침 알림 퍼사드 | 13.5 | `test_briefing.py` (6개) | 20분 |
| 팀 점검 | | | | 20분 |
| 정리 | 제출 | | | 10분 |

## 준비 (5분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week13/starter/
├── weather.py           우리 약속: Weather, WeatherProvider, UnknownCityError
├── kma_client.py        기상청 클라이언트(외부 라이브러리라고 가정). 고치지 않는다
├── owm_client.py        해외 날씨 서비스 클라이언트(외부 라이브러리라고 가정). 고치지 않는다
├── schedule.py          일정(Event, Calendar)과 표본 일정
├── adapters.py          실습 1, 2
├── providers.py         실습 2
├── notifiers.py         실습 3
├── briefing.py          실습 4
├── morning.py           실습 4. 지금은 모든 일을 main 하나가 한다
└── test_*.py            실습마다 하나
```

처음 상태를 확인한다.

```sh
cd labs/week13/starter
python -m pytest -q
python morning.py
```

테스트는 `25 failed, 6 passed`다. `morning.py`는 기록 두 줄(`INFO providers: 날씨 요청: 서울`, `INFO providers: 날씨 응답: 서울 18.5도`) 뒤에 알림 두 줄을 출력한다.

```
[3월 2일 아침 알림] 서울 18.5도, 습도 60%
일정 2개: 09:00 프로그래밍 방법론, 14:00 팀 회의
```

실습 4가 끝난 뒤에도 같은 알림이 나와야 한다.

---

## 실습 1. 해외 날씨 서비스 어댑터 (20분)

### 이론 연결

- 13.1: 어댑터는 이름, 자료의 모양, 단위, 예외를 바꾸어 외부 라이브러리를 우리 약속(`WeatherProvider`)에 맞춘다.
- CC 8.4와 3주차: 예외는 추상화 수준에 맞게 바꾸어 던지고, `from error`로 원인을 남긴다.
- 11주차: 같은 약속을 지키는 구현들에 같은 테스트를 돌린다(계약 테스트).

### 예제 설명

기상청 어댑터(`KmaAdapter`)는 채워져 있다. 해외 서비스 어댑터(`OwmAdapter`)의 `current`를 docstring의 세 가지 규칙대로 채운다. 해외 서비스는 서울을 기상청과 조금 다르게(18.6도, 습도 61%) 알려 준다. 서비스마다 값이 다를 수 있다는 것도 실제와 같다.

### 코드 설명

채워 둔 기상청 어댑터다.

```python
class KmaAdapter:
    STATIONS = {"서울": "108", "부산": "159", "대전": "133"}  # 도시 이름 -> 관측소 번호

    def __init__(self, client: KmaClient) -> None:
        self.client = client

    def current(self, city: str) -> Weather:
        try:
            station = self.STATIONS[city]
        except KeyError:
            raise UnknownCityError(city) from None
        data = self.client.get_observation(station)
        return Weather(city=city, temperature_c=float(data["T1H"]), humidity=int(data["REH"]))
```

- 클라이언트를 생성자로 받는다(합성). 테스트에서 연결이 끊기는 클라이언트(`KmaClient(fail_times=2)`)를 넣을 수 있다.
- 표에 없는 도시는 우리 쪽 예외로 바꾼다. `from None`은 `KeyError`를 원인으로 남기지 않는다는 뜻이다. 어댑터 안의 표를 찾다 실패했다는 것은 쓰는 쪽이 알 필요가 없는 세부이기 때문이다.
- 문자열 `"18.5"`, `"60"`을 `float`, `int`로 바꾼다.

해외 서비스 클라이언트의 모양은 이렇다(`owm_client.py`).

```python
class OwmClient:
    def fetch(self, q: str) -> OwmResponse: ...   # q는 영문 도시 이름. 모르면 OwmError


@dataclass(frozen=True)
class OwmResponse:
    name: str
    main_temp: float      # 켈빈
    main_humidity: int    # 퍼센트
```

테스트 파일 끝의 계약 테스트는 두 어댑터에 같은 검사를 한다.

```python
@pytest.mark.parametrize("provider", [KmaAdapter(KmaClient()), OwmAdapter(OwmClient())], ids=["kma", "owm"])
def test_provider_keeps_the_promise(provider):
    weather = provider.current("서울")
    assert weather.city == "서울"
    assert isinstance(weather.temperature_c, float)
    assert isinstance(weather.humidity, int)
    with pytest.raises(UnknownCityError):
        provider.current("화성")
```

### 따라 하기

1. 처음 상태를 본다.

   ```sh
   python -m pytest -q test_adapters.py
   ```

   `5 failed, 3 passed`다.

2. `OwmAdapter.current`를 채운다.

   - 맨 위의 import를 `from owm_client import OwmClient, OwmError`로 바꾼다.
   - `CITY_NAMES`에서 영문 이름을 찾는다. 없으면 `UnknownCityError(city)`를 `from None`으로 던진다.
   - `self.client.fetch(name)`을 부른다. `OwmError`가 나면 `UnknownCityError(city)`를 `from error`로 던진다.
   - 기온은 `ZERO_CELSIUS_IN_KELVIN`을 빼서 섭씨로 바꾸고 `round(..., 1)`로 반올림한다.

   `8 passed`가 되어야 한다.

3. 두 가지를 일부러 빼 보고 결과를 적은 뒤 되돌린다.

   - `round`를 빼면 `test_owm_seoul`이 `temperature_c: 18.600000000000023 != 18.6`으로 실패한다. `test_owm_busan`도 같은 이유로 실패한다.
   - `from error`를 빼면 `test_owm_city_unknown_to_service_keeps_cause`가 실패한다. 빼기 전과 뺀 뒤에 각각 다음을 실행해 오류 기록의 가운데 줄을 비교한다.

     ```sh
     python -c "from adapters import OwmAdapter; from owm_client import OwmClient; OwmAdapter(OwmClient()).current('대전')"
     ```

     `from error`가 있으면 "The above exception was the direct cause of the following exception", 없으면 "During handling of the above exception, another exception occurred"가 나온다.

4. 커밋한다.

   ```sh
   git add adapters.py
   git commit -m "13주차: 해외 날씨 서비스 어댑터"
   ```

### 확인

- `OwmAdapter`가 바꾸는 것을 13.1의 네 가지(이름, 모양, 단위, 예외)로 나누어 코드의 줄과 짝지어라.
- 대전은 `CITY_NAMES`에 있지만 해외 서비스가 모른다. 이 경우와 제주(표에 없음)의 경우에 예외의 원인(`__cause__`)은 각각 무엇인가? 왜 다르게 했는가?
- 기상청 클라이언트의 `LookupError`는 어댑터 밖으로 나갈 수 있는가? 나갈 수 있다면 어떤 상황인가?

---

## 실습 2. 캐시 제공자와 `@retry` (30분)

### 이론 연결

- 13.2: 같은 약속을 지키는 객체로 감싸 기능을 더한다(데코레이터 패턴). 감싸는 순서가 동작을 바꾼다.
- 13.3: 함수를 받아 함수를 돌려주는 Python 데코레이터. 매개변수가 있는 데코레이터와 `functools.wraps`.
- 11주차: 시계를 주입하면 시간이 지나는 상황을 테스트가 직접 만든다.

### 예제 설명

`providers.py`의 `LoggingProvider`는 채워져 있다. 같은 모양으로 `CachingProvider.current`를 채운다. 그다음 `retry` 데코레이터를 완성하고, 기상청 어댑터의 `current`에 붙여 연결이 잠깐 끊겨도 버티게 한다.

### 코드 설명

테스트에 쓰는 가짜 두 가지다.

```python
class SpyProvider:
    """받은 요청을 기록하는 가짜 제공자."""

    def __init__(self):
        self.requests = []

    def current(self, city):
        self.requests.append(city)
        return Weather(city, 10.0, 50)


class FakeClock:
    """부르면 now를 돌려주는 가짜 시계. 테스트가 now를 직접 옮긴다."""

    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now
```

- `SpyProvider`는 감싸이는 안쪽 객체 역할이다. `requests`를 보면 캐시가 안쪽까지 요청을 보냈는지 안다(11주차의 스파이).
- `FakeClock`은 `__call__`이 있어 함수처럼 부를 수 있다. `clock.now += 599`로 599초가 지난 상황을 만든다. 테스트는 기다리지 않는다.

```python
def test_cache_reuses_result_within_ttl():
    spy, clock = SpyProvider(), FakeClock()
    provider = CachingProvider(spy, clock, ttl_seconds=600)
    first = provider.current("서울")
    clock.now += 599
    assert provider.current("서울") == first
    assert spy.requests == ["서울"]
```

599초 뒤에는 캐시를 쓰고, 600초 뒤에는 다시 가져와야 한다(`test_cache_expires_after_ttl`). 경계는 "지나지 않았으면 쓴다", 곧 `now - fetched_at < ttl_seconds`다.

`retry`의 뼈대에는 타입 힌트와 `times` 검사가 들어 있다. `decorate` 안을 13.3의 코드처럼 채운다. 테스트는 일정 횟수만큼 실패하는 함수를 만들어 쓴다.

```python
def make_flaky(failures, error=ConnectionError):
    calls = []

    def fetch():
        """잠깐씩 끊기는 함수."""
        calls.append(1)
        if len(calls) <= failures:
            raise error("끊김")
        return "자료"

    return fetch, calls
```

`fetch`는 `calls`를 기억하는 클로저다. 테스트는 `retry(times=3)(fetch)()`처럼 `@` 없이 데코레이터를 직접 부른다. `@retry(times=3)`를 붙인 것과 같다.

### 따라 하기

1. 처음 상태를 본다.

   ```sh
   python -m pytest -q test_providers.py
   ```

   `10 failed, 2 passed`다.

2. `CachingProvider.current`를 채운다. 시계를 한 번 읽고, 캐시에 그 도시의 결과가 있고 `ttl_seconds`초가 지나지 않았으면 그것을 돌려준다. 아니면 안쪽에서 가져와 시각과 함께 캐시에 넣고 돌려준다. `5 failed, 7 passed`가 된다. 감싸는 순서 테스트 두 개도 여기서 통과한다.

3. `retry`의 `decorate`를 채운다. 먼저 `functools.wraps` **없이** 쓴다.

   ```python
       def decorate(func: Callable[P, R]) -> Callable[P, R]:
           def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
               for attempt in range(1, times):
                   try:
                       return func(*args, **kwargs)
                   except exceptions as error:
                       logger.warning("%s 실패(%d/%d): %s", func.__qualname__, attempt, times, error)
               return func(*args, **kwargs)

           return wrapper
   ```

   `2 failed, 10 passed`다. 하나는 `assert 'wrapper' == 'fetch'`로 실패한다. 이제 맨 위에 `import functools`를 더하고 `def wrapper` 바로 위에 `@functools.wraps(func)`를 붙인다. `1 failed, 11 passed`가 된다.

4. 남은 하나(`test_kma_adapter_survives_flaky_connection`)를 위해 `adapters.py`에서 `from providers import retry`를 하고, `KmaAdapter.current` 위에 `@retry(times=3)`를 붙인다.

   ```sh
   python -m pytest -q test_providers.py test_adapters.py
   python -c "import logging; logging.basicConfig(format='%(levelname)s %(name)s: %(message)s'); from adapters import KmaAdapter; from kma_client import KmaClient; print(KmaAdapter(KmaClient(fail_times=2)).current('서울'))"
   ```

   테스트는 `20 passed`다. 둘째 명령은 경고 두 줄과 결과를 출력한다.

   ```
   WARNING providers: KmaAdapter.current 실패(1/3): 기상청 서버에 연결하지 못했습니다
   WARNING providers: KmaAdapter.current 실패(2/3): 기상청 서버에 연결하지 못했습니다
   Weather(city='서울', temperature_c=18.5, humidity=60)
   ```

   `fail_times=5`로 바꾸어 실행해 보고, 경고 몇 줄 뒤에 어떤 예외가 나는지 적는다.

5. 커밋한다.

   ```sh
   git commit -am "13주차: 캐시 제공자와 재시도 데코레이터"
   ```

### 확인

- `test_wrapping_order_changes_behavior`의 두 경우(기록 4줄, 2줄)를 13.2의 표로 설명하라. 실제 프로그램에서 "서비스에 몇 번 요청했는가"를 알고 싶다면 어느 순서로 조립하는가?
- `OwmAdapter.current`에도 `@retry`를 붙이는 것이 좋은가? 해외 서비스 클라이언트가 내는 예외를 보고 답하라.
- 재시도를 함수 데코레이터 대신 `CachingProvider`처럼 감싸는 객체(`RetryingProvider`)로 만들 수도 있다. 둘 중 무엇이 조립할 때 더 유연한가? 13.3의 비교표를 참고하라.

---

## 실습 3. 발송기 그룹 (15분)

### 이론 연결

- 13.4: 잎(`EmailNotifier`, `SmsNotifier`)과 묶음(`NotifierGroup`)이 같은 약속(`Notifier`)을 지키면, 쓰는 쪽은 받는 사람이 한 명인지 그룹인지 몰라도 된다.
- 재귀: 그룹은 받은 요청을 구성원에게 넘긴다. 구성원이 그룹이면 다시 넘긴다. 잎에서 멈춘다.

### 예제 설명

`NotifierGroup`의 `send`와 `count`를 채운다. 문자 발송기는 첫 줄만 보낸다는 점이 이메일 발송기와 다르다. 그룹은 이 차이를 몰라도 된다.

### 코드 설명

```python
def test_group_inside_group():
    kim, lee, park = EmailNotifier("kim@example.com"), EmailNotifier("lee@example.com"), SmsNotifier("010-3333-4444")
    backend = NotifierGroup("백엔드", [lee, park])
    team = NotifierGroup("개발팀", [kim, backend])
    team.send("배포 시작")
    assert [kim.sent, lee.sent, park.sent] == [["배포 시작"]] * 3
    assert team.count() == 3
```

13.4의 트리 그림과 같은 구조다. 그룹 안에 그룹이 있어도 `send`와 `count`는 한 단계만 생각해서 쓰면 된다. "내 구성원 각각에게 부탁한다."

### 따라 하기

1. `python -m pytest -q test_notifiers.py`를 실행한다. `4 failed, 1 passed`다.

2. `send`는 구성원 모두의 `send`를 부르고, `count`는 구성원들의 `count`를 더한다. 구성원이 잎인지 그룹인지 묻는 코드(`isinstance`)는 쓰지 않는다. `5 passed`가 된다.

3. 순환 실험을 한다.

   ```sh
   python -c "from notifiers import NotifierGroup; g = NotifierGroup('g'); g.add(g); g.send('x')"
   ```

   마지막 줄이 `RecursionError: maximum recursion depth exceeded`다.

4. 커밋한다.

   ```sh
   git commit -am "13주차: 발송기 그룹(컴포지트)"
   ```

### 확인

- 김 씨가 "개발팀"과 "백엔드"에 모두 들어 있고, 두 그룹을 묶은 "전체" 그룹에 공지를 보내면 김 씨는 몇 번 받는가? 코드로 확인하고, 막으려면 무엇을 바꿔야 하는지 적어라.
- `add`는 `Notifier` 약속에 없고 `NotifierGroup`에만 있다. `notifier: Notifier`로 받은 변수에 `notifier.add(...)`를 부르면 mypy는 무엇이라고 하는가? 13.4의 "투명성과 안전성" 중 어느 쪽을 택한 것인가?

---

## 실습 4. 아침 알림 퍼사드 (20분)

### 이론 연결

- 13.5: 여러 부품에 단순한 입구 하나(퍼사드). 퍼사드는 순서와 정책(날씨를 못 가져오면 어떻게 하는가)을 가진다.
- 13.5와 11주차: 퍼사드는 부품을 만들지 않고 받는다. 부품을 만들어 조립하는 일은 조립 지점(`build_briefing`)이 한다.

### 예제 설명

`morning.py`의 `main`이 하던 일을 둘로 나눈다. 메시지를 만들어 보내는 일은 `MorningBriefing.send`로 옮기고, `morning.py`에는 부품을 만들어 조립하는 `build_briefing`과, 그것을 불러 실행하는 짧은 `main`만 남긴다. 조립할 때 실습 1~3에서 만든 것을 모두 쓴다.

### 코드 설명

```python
class StubWeather:
    """정해진 날씨를 돌려주거나, 정해진 예외를 낸다."""

    def __init__(self, error=None):
        self.error = error

    def current(self, city):
        if self.error is not None:
            raise self.error
        return Weather(city, 18.5, 60)


@pytest.mark.parametrize("error", [ConnectionError("끊김"), UnknownCityError("서울")], ids=["connection", "unknown"])
def test_weather_failure_still_sends(error):
    message = make_briefing(StubWeather(error), EmailNotifier("me@example.com")).send(MARCH_2)
    assert message.split("\n")[0] == "[3월 2일 아침 알림] 서울 날씨 정보를 가져오지 못했습니다"
```

- 퍼사드가 부품을 받으므로 테스트는 원하는 대로 실패하는 날씨 제공자(스텁)를 넘길 수 있다.
- 마지막 테스트(`test_assembled_program_sends_briefing`)는 `morning.build_briefing()`으로 조립한 진짜 부품들로 알림을 보낸다. 이 테스트는 `build_briefing`을 테스트 함수 안에서 import한다. 맨 위에서 import하면 `build_briefing`이 아직 없을 때 파일 전체를 불러오지 못해 다른 테스트도 실행되지 않기 때문이다.

### 따라 하기

1. `python -m pytest -q test_briefing.py`를 실행한다. `6 failed`다.

2. `morning.py`의 `main`에서 메시지를 만들고 보내는 부분을 `MorningBriefing.send`로 옮긴다. 날씨 줄과 일정 줄을 만드는 부분은 `_weather_line()`, `_event_line(day)` 같은 작은 메서드로 나누면 `send`가 짧아진다. `1 failed, 5 passed`가 된다. 남은 하나는 `build_briefing`이 아직 없어서 `ImportError`로 실패한다.

3. `morning.py`를 고친다.

   ```python
   def build_briefing() -> MorningBriefing:
       """부품을 만들어 조립한다. 날씨 서비스나 받는 사람을 바꿀 때는 여기만 고친다."""
       weather = CachingProvider(LoggingProvider(KmaAdapter(KmaClient())), clock=time.monotonic)
       notifier = NotifierGroup("나", [EmailNotifier("me@example.com"), SmsNotifier("010-0000-0000")])
       return MorningBriefing(weather, Calendar(SAMPLE_EVENTS), notifier, city="서울")


   def main() -> None:
       logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
       print(build_briefing().send(date(2026, 3, 2)))
   ```

   import도 맞게 고친다(`import time`, `from briefing import MorningBriefing`, 실습 2·3의 클래스들). 쓰지 않게 된 import는 지운다. `ruff check .`가 알려 준다.

4. 확인한다.

   ```sh
   python -m pytest -q
   python morning.py
   ruff check .
   mypy .
   ```

   `31 passed`가 나오고, `morning.py`는 준비 때와 같은 알림을 출력해야 한다.

5. 커밋한다.

   ```sh
   git commit -am "13주차: 아침 알림 퍼사드와 조립 지점"
   ```

### 확인

- 처음의 `main`이 직접 알고 있던 클래스와 함수를 모두 적어라. 고친 뒤 알림을 보내는 쪽(`main`의 마지막 줄)이 아는 것은 무엇인가?
- "매시간 날씨만 문자로 보내기"가 새로 필요해졌다. `MorningBriefing`에 메서드를 더하는 것과 새 퍼사드를 만드는 것 중 무엇이 나은가? 13.5의 "치르는 것"을 참고하라.
- 해외 서비스로 바꾸려면 어느 파일의 어느 줄을 고치는가? 그 밖의 파일은 고칠 필요가 없는 이유를 이번 주의 패턴으로 설명하라.

---

## 팀 점검 (20분)

[팀 프로젝트 안내](../../PROJECT.md)의 13주차 점검 항목을 준비해 보여 준다.

- 구조 패턴 적용 후보와 판단: 프로젝트에서 외부 라이브러리나 파일 형식을 직접 다루는 곳(어댑터 후보), 여러 곳에 반복되는 앞뒤 처리(데코레이터 후보), 낱개와 묶음이 함께 나오는 곳(컴포지트 후보), 쓰는 쪽이 부품을 너무 많이 아는 곳(퍼사드 후보)을 표로 정리하고, 적용할지 판단과 근거를 적는다.
- 디버깅 기록 1건: 프로젝트 중 만난 결함 하나를 5주차 형식(재현, 가설과 실험, 원인, 수정, 회귀 테스트)으로 기록한다.

---

## 정리와 제출 (10분)

다음을 제출한다.

- 고친 파일들과 `python -m pytest -q`(31개 통과), `ruff check .`, `mypy .` 결과
- 실습 1: 3번의 두 실험 결과(실패 메시지, 오류 기록의 가운데 줄)
- 실습 2: `wraps` 없이 실패한 메시지, `fail_times=5`로 실행한 결과
- 실습 3: 순환 실험 결과
- 실습 4: 고친 뒤 `morning.py` 실행 결과
- 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 어댑터 | 20% | 이름, 모양, 단위, 예외를 모두 바꾸고, 외부 예외가 밖으로 새지 않으며, 원인을 남겼다 |
| 데코레이터 패턴과 Python 데코레이터 | 30% | 캐시가 약속을 지키며 시계를 주입받고, `retry`가 정한 예외만 정한 횟수만큼 다시 시도하며 이름을 유지한다 |
| 컴포지트 | 15% | 그룹이 구성원의 종류를 묻지 않고 재귀로 동작한다 |
| 퍼사드와 조립 | 25% | 퍼사드가 부품을 받기만 하고, 정책이 퍼사드 한 곳에 있으며, 조립이 `build_briefing` 한 곳에 있다 |
| 확인 질문 | 10% | |

### 더 해 보기

- `NotifierGroup.add`가 순환을 막게 한다. 자기 자신을, 또는 자기를 구성원으로 가진 그룹을 넣으려 하면 `ValueError`를 던진다. 테스트를 먼저 쓴다.
- 기상청 서비스가 연결에 실패하면 해외 서비스로 대신 묻는 `FallbackProvider(primary, secondary)`를 만든다. 이것은 이번 주의 어느 패턴에 가장 가까운가? 감싸는 순서(캐시, 기록, 대체)를 어떻게 정할지도 생각해 본다.

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week13/solution/`](../../labs/week13/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
