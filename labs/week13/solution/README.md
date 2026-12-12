---
title: 13주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-12
---

# 13주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더는 실습 1~4를 모두 마친 상태다.

```sh
cd labs/week13/solution
python -m pytest -q      # 31 passed
ruff check .             # All checks passed!
mypy .                   # Success: no issues found in 13 source files
python morning.py
```

테스트 파일을 뺀 모듈들은 `mypy --strict`도 통과한다.

## 단계별 기대 결과

Python 3.12, pytest 8 환경에서 실제로 실행한 결과다.

| 시점 | `test_adapters` | `test_providers` | `test_notifiers` | `test_briefing` |
|---|---|---|---|---|
| 처음 | 3 passed, 5 failed | 2 passed, 10 failed | 1 passed, 4 failed | 6 failed |
| 실습 1 완료 | 8 passed | | | |
| 실습 1에서 `round`와 `from error`를 둘 다 뺐을 때 | 5 passed, 3 failed | | | |
| 실습 2의 2단계 후(캐시) | | 7 passed, 5 failed | | |
| 실습 2의 3단계, `wraps` 없이 | | 10 passed, 2 failed | | |
| 실습 2의 3단계, `wraps` 붙인 뒤 | | 11 passed, 1 failed | | |
| 실습 2의 4단계 후(`@retry` 적용) | 8 passed | 12 passed | | |
| 실습 3 완료 | | | 5 passed | |
| 실습 4의 2단계 후(퍼사드) | | | | 5 passed, 1 failed (`ImportError`) |
| 실습 4의 3단계 후(조립) | | | | 6 passed |

폴더 전체로는 처음 `25 failed, 6 passed`, 마지막 `31 passed`다.

## 실습별 메모

### 실습 1

- `round`를 `Weather`가 아닌 출력할 때(`f"{...:.1f}"`) 해결하려는 학생이 있다. 화면에는 맞게 나오지만 값 자체는 `18.600000000000023`이라 비교와 캐시 키 등에서 문제가 남는다. 표현은 어댑터가 정한다는 점을 짚는다.
- `except OwmError:` 블록 안에서 `from` 없이 다시 던지면 `__cause__`는 `None`이고 `__context__`에만 원래 예외가 남는다. 테스트가 `__cause__`를 확인하므로 실패한다.

확인 질문 답:

- 이름: `CITY_NAMES` 조회와 `fetch`를 `current`로 감싼 것. 모양: `OwmResponse` → `Weather`. 단위: 켈빈 빼기와 `round`. 예외: `OwmError` → `UnknownCityError`.
- 대전은 서비스가 모른다는 사실이 원인이므로 `OwmError`를 원인으로 남긴다(`from error`). 제주는 어댑터의 표에 없다는 것이 전부이고, 그 `KeyError`는 어댑터 내부의 세부라 원인으로 남기지 않는다(`from None`).
- `STATIONS`의 관측소 번호를 잘못 적으면 기상청 클라이언트의 `LookupError`가 밖으로 나간다. `UnknownCityError`가 `LookupError`의 하위 클래스이므로 `except LookupError`로 잡는 쪽에서는 구분되지 않는다. 표를 시험하는 테스트로 막는다.

### 실습 2

- `CachingProvider`에서 `ttl_seconds` 경계를 `<=`로 쓰면 `test_cache_expires_after_ttl`이 실패한다.
- 시계를 두 번 읽는 구현(검사할 때 한 번, 저장할 때 한 번)도 테스트는 통과한다. 실제 시계에서는 두 값이 조금 다르다는 점만 짚는다.
- `retry`를 반복문 안에서 모두 시도하고 마지막에 `raise`를 쓰면, 마지막 예외를 변수에 담아 두어야 하고 mypy가 `Missing return statement`를 낼 수 있다. 마지막 시도를 반복문 밖에 두는 풀이를 보여 준다.
- `@retry(times=3)`를 `KmaAdapter.current`에 붙인 뒤 `fail_times=5`로 실행하면 경고 두 줄(`KmaAdapter.current 실패(1/3)`, `(2/3)`) 뒤에 `ConnectionError: 기상청 서버에 연결하지 못했습니다`가 난다. 세 번째 실패는 경고 없이 예외로 나간다.

확인 질문 답:

- 기록이 바깥이면 모든 요청이 기록을 지나고(2요청 × 2줄), 캐시가 바깥이면 두 번째 요청은 캐시에서 멈춰 안쪽의 기록까지 가지 않는다(1요청 × 2줄). 서비스 요청 횟수를 알고 싶으면 `CachingProvider(LoggingProvider(...))`로 조립한다.
- 붙이지 않는다. 해외 서비스 클라이언트는 연결 오류를 흉내 내지 않고, 내는 예외(`OwmError`)는 "모르는 도시"라 다시 시도해도 같다.
- 감싸는 객체가 더 유연하다. 서비스마다, 조립할 때마다 붙일지와 횟수를 바꿀 수 있다. 함수 데코레이터는 정의에 고정되어, `KmaAdapter`를 쓰는 모든 곳이 재시도를 하게 된다.

### 실습 3

- `count`를 `len(self.members)`로 쓰는 실수가 흔하다. `test_group_inside_group`이 `2 == 3`으로 실패한다.

확인 질문 답:

- 두 번 받는다(`['공지', '공지']`). 막으려면 그룹이 보내기 전에 잎을 모아 중복을 없애야 한다. 그러려면 "잎 목록을 내놓는다"는 연산이 약속에 더해지거나 그룹이 구성원의 종류를 물어야 하므로, 단순함과 바꾸는 셈이다.
- `"Notifier" has no attribute "add"  [attr-defined]`. 안전성을 택했다.

### 실습 4

- 퍼사드 안에서 `KmaAdapter(KmaClient())`를 직접 만드는 학생이 있다. 그러면 `StubWeather`를 넘길 수 없어 실패 정책 테스트를 쓸 수 없다(확인 질문 13.5).
- `morning.py`에 `UnknownCityError` import가 남아 있으면 `ruff check .`가 `F401`로 알려 준다.

확인 질문 답:

- 처음: `LoggingProvider`, `KmaAdapter`, `KmaClient`, `Calendar`, `SAMPLE_EVENTS`, `EmailNotifier`, `UnknownCityError`, 메시지 모양, 날씨 실패 정책. 고친 뒤 보내는 쪽은 `build_briefing()`과 `send(day)`만 안다.
- 새 퍼사드가 낫다. 쓰임새가 다르고(받는 사람, 주기, 내용), 한 퍼사드에 쓰임새를 계속 붙이면 커진다. 날씨 줄을 만드는 코드처럼 겹치는 부분은 함수로 빼서 둘이 함께 쓴다.
- `morning.py`의 `build_briefing`에서 `KmaAdapter(KmaClient())`를 `OwmAdapter(OwmClient())`로 바꾸는 한 줄이다. 퍼사드와 데코레이터는 `WeatherProvider` 약속에만 의존하고, 서비스의 세부는 어댑터 안에 있기 때문이다.

## 시간이 모자랄 때

실습 1의 3번(일부러 빼 보기)과 실습 3의 순환 실험은 강사가 시연으로 대신할 수 있다. 실습 2가 가장 길다. 3단계에서 `wraps` 없이 먼저 써 보는 과정은 건너뛰고 확인 질문으로만 다루어도 된다.
