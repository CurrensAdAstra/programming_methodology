---
title: 10주차 Session 2 (실습) - 주차 요금을 객체로 다시 설계하기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 10주차 Session 2 (실습, 2시간): 주차 요금을 객체로 다시 설계하기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md) · [팀 프로젝트 안내](../../PROJECT.md)

## 실습 개요

상속으로 짠 예전 코드(`legacy_parking.py`)는 **고치지 않고** 비교 기준으로 둔다. 새 설계는 `parking.py`에 처음부터 만든다. 실습마다 테스트 파일이 하나씩 준비되어 있고, 그 실습을 끝내면 그 파일의 테스트가 통과한다. 마지막 15분은 팀 프로젝트를 시작한다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 통과시킬 테스트 | 시간 |
|---|---|---|---|---|
| 준비 | 예전 코드와 규칙 읽기 | | | 10분 |
| 실습 1 | 주차권 클래스: 자료, 동작, 불변식 | 10.1, 10.2 | `test_ticket.py` (7개) | 25분 |
| 실습 2 | 상속 계층 분석 | 10.3 | (분석 과제) | 15분 |
| 실습 3 | 합성으로 할인 나타내기 | 10.4 | `test_vehicle.py` (7개), `test_same_as_legacy.py` (20개) | 25분 |
| 실습 4 | 프로토콜과 다형성 | 10.5 | `test_discount_policy.py` (5개) | 25분 |
| 팀 프로젝트 | 팀 구성과 주제 제안 | | | 15분 |
| 정리 | 제출 | | | 5분 |

## 준비 (10분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week10/starter/
├── legacy_parking.py          예전 코드(상속). 고치지 않는다
├── parking.py                 새 설계. 요금 규칙과 base_fee만 있다
├── test_ticket.py             실습 1
├── test_vehicle.py            실습 3
├── test_same_as_legacy.py     실습 3 (새 설계와 예전 코드의 요금 비교)
└── test_discount_policy.py    실습 4
```

```sh
cd labs/week10/starter
python legacy_parking.py
python -m pytest -q test_ticket.py
```

- 예전 코드는 차량 네 종류의 1시간 45분 주차 요금을 출력한다(5,000원, 2,500원, 3,500원, 2,500원).
- 테스트는 `ImportError: cannot import name 'Ticket'`으로 수집 단계에서 실패한다. 아직 만들지 않은 클래스를 가져오기 때문이다. 실습마다 그 실습의 테스트 파일만 지정해 실행한다.

`parking.py` 맨 위의 요금 규칙과 `base_fee` 함수를 읽어 둔다. 기본 요금 계산은 이미 만들어져 있으므로, 이번 실습은 클래스 설계에만 집중한다.

---

## 실습 1. 주차권 클래스: 자료, 동작, 불변식 (25분)

### 이론 연결

- 10.1: 자료(번호, 입차·출차 시각)와 그 자료를 다루는 동작(주차 시간 계산)을 한 클래스에 둔다. 계산은 한 곳에만 있다.
- 10.2: 불변식(번호가 있고, 출차가 입차보다 앞서지 않는다)은 생성할 때 `__post_init__`에서 확인한다. `frozen=True`로 만든 뒤 바꿀 수 없게 한다.

### 예제 설명

예전 코드는 주차권을 사전으로 나타내고, 주차 시간을 `parking_fee` 안에서 계산한다. 그 계산에는 하루를 넘긴 주차를 잘못 세는 결함이 있다. 새 설계에서는 주차권을 `Ticket` 클래스로 만들고, 주차 시간 계산을 메서드로 둔다.

### 코드 설명

테스트가 요구하는 것은 다음과 같다.

```python
Ticket("12가3456", at(2, 9), at(2, 10, 45)).parked_minutes() == 105     # 같은 날
Ticket("12가3456", at(2, 23, 30), at(3, 0, 40)).parked_minutes() == 70   # 자정을 넘김
Ticket("12가3456", at(2, 9), at(3, 10)).parked_minutes() == 1_500        # 25시간
Ticket("12가3456", at(2, 10), at(2, 9))      # ValueError: 출차가 입차보다 앞섬
Ticket("", at(2, 9), at(2, 10))              # ValueError: 번호가 비어 있음
ticket.exited_at = at(2, 11)                 # FrozenInstanceError: 바꿀 수 없음
```

- 생성자 인자는 순서대로 번호, 입차 시각, 출차 시각이다. 필드 이름은 테스트에 맞춰 `plate`, `entered_at`, `exited_at`으로 한다.
- 두 `datetime`을 빼면 `timedelta`가 나온다. `timedelta.total_seconds()`는 전체 초를 실수로 돌려준다. `timedelta.seconds`는 **하루를 뺀 나머지 초**다. 예전 코드의 결함이 여기서 생긴다.
- 규칙상 초는 버린다. 전체 초를 정수로 바꾼 뒤 60으로 나눈 몫(`// 60`)을 쓴다.

모양은 다음과 같다.

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Ticket:
    """주차권 한 장. 만든 뒤에는 바꿀 수 없다."""

    plate: str
    entered_at: datetime
    exited_at: datetime

    def __post_init__(self) -> None:
        ...  # 불변식 확인

    def parked_minutes(self) -> int:
        ...
```

### 따라 하기

1. `parking.py`의 "실습 1" 자리에 `Ticket`을 만든다. 가져오기(`dataclass`, `datetime`)는 파일 맨 위에 둔다.

2. 테스트한다.

   ```sh
   python -m pytest -q test_ticket.py
   ```

   `7 passed`가 될 때까지 고친다.

3. 예전 코드로 25시간 주차 요금을 계산해 본다.

   ```sh
   python -c "from datetime import datetime; import legacy_parking as l; print(l.parking_fee(l.Car('x'), {'in': datetime(2026, 3, 2, 9), 'out': datetime(2026, 3, 3, 10)}))"
   ```

   결과를 적고, 규칙대로라면 얼마여야 하는지 `base_fee`로 계산해 비교한다.

4. 커밋한다.

   ```sh
   git add parking.py
   git commit -m "10주차: Ticket 클래스(불변식, 주차 시간)"
   ```

### 확인

- 3번에서 예전 코드는 얼마를 냈는가? 이 결함이 사전 방식 코드의 여러 곳에 복사되어 있었다면 고치는 일은 어떻게 되었겠는가?
- 불변식 확인을 `__post_init__`이 아니라 `parked_minutes` 안에서 했다면 무엇이 달라지는가? 잘못된 주차권은 언제 발견되는가?
- `frozen=True`를 빼면 어느 테스트가 실패하는가? 그 테스트가 지키려는 것은 무엇인가?

---

## 실습 2. 상속 계층 분석 (15분)

### 이론 연결

- 10.3: 성질의 조합을 상속으로 나타내면 성질이 하나 늘 때마다 클래스 수가 두 배가 된다. 다중 상속의 모호함을 피하려다 같은 값이 여러 곳에 복사된다.

### 예제 설명

`legacy_parking.py`의 차량 클래스 네 개를 분석한다. "장애인 차량 80% 할인"이 추가되면 이 구조에서 무엇을 해야 하는지 따져 본다. 코드는 고치지 않는다.

### 코드 설명

```python
class ElectricCompactCar(CompactCar):
    """경차이면서 전기차. 두 할인 중 큰 것 하나만 적용한다."""

    def discount_rate(self):
        return max(super().discount_rate(), 30)
```

- `super().discount_rate()`는 상위 클래스(`CompactCar`)의 메서드를 부른다. 50이 돌아온다.
- 전기차 할인율 30은 `ElectricCar`에도 있다. 같은 값이 두 곳에 있다.
- 이 클래스가 `ElectricCar`가 아니라 `CompactCar`를 상속한 것은 작성자의 선택이다. 반대로 했어도 동작은 같다. 그 선택의 이유는 코드 어디에도 없다.

### 따라 하기

1. 네 클래스의 상속 관계를 나무 모양으로 그린다.

2. 장애인 차량 할인을 더한다고 가정하고, 아래 표를 채운다.

   | 차량 성질의 수 | 필요한 클래스 수 | 클래스 이름 목록 |
   |---|---|---|
   | 2(경차, 전기차) | 4 | `Car`, `CompactCar`, `ElectricCar`, `ElectricCompactCar` |
   | 3(장애인 추가) | | |
   | 4(국가유공자 추가) | | |

3. 다음 질문에 답을 적는다.
   - 전기차 할인율이 30%에서 40%로 바뀌면, 장애인 할인을 추가한 뒤의 계층에서 몇 곳을 고쳐야 하는가?
   - 운행 중인 차가 전기차로 개조되었다. 이미 만들어진 `CompactCar` 객체를 어떻게 처리해야 하는가?

### 확인

- 2번 표에서 성질이 n개일 때 클래스 수를 식으로 쓴다면?
- 이 계층에서 클래스마다 다른 것은 동작인가, 값인가? 그 답이 실습 3의 설계에 어떤 힌트를 주는가?

---

## 실습 3. 합성으로 할인 나타내기 (25분)

### 이론 연결

- 10.4: 바뀌는 부분(어떤 할인을 받는가)을 분리해 객체로 가진다(has-a). 상속(is-a)보다 합성을 먼저 생각한다.
- 10.4: 차이가 값뿐이면 하위 클래스를 만들지 않는다. 클래스 하나와 값 여러 개로 나타낸다.

### 예제 설명

할인을 `FixedDiscount(이름, 할인율)` 값 객체로 만들고, 차량은 할인 목록을 가지게 한다. 경차, 전기차, 장애인 할인은 클래스가 아니라 상수 세 개가 된다. 요금 함수 `parking_fee(ticket, discounts)`는 할인 목록에서 가장 큰 할인율 하나만 적용한다. 그리고 새 설계가 예전 코드와 같은 요금을 내는지(하루 안의 주차에 대해) 비교 테스트로 확인한다.

### 코드 설명

테스트가 요구하는 이름은 다음과 같다.

| 이름 | 종류 | 내용 |
|---|---|---|
| `FixedDiscount` | 클래스 | 필드 `name: str`, `percent: int`. 바꿀 수 없다 |
| `COMPACT`, `ELECTRIC`, `DISABLED` | 상수 | 경차 50, 전기차 30, 장애인 80 |
| `Vehicle` | 클래스 | 필드 `plate: str`, `discounts: tuple[FixedDiscount, ...]`(기본값 빈 튜플). 바꿀 수 없다 |
| `parking_fee(ticket, discounts)` | 함수 | 요금(원). 할인율이 가장 큰 할인 하나만 적용, 원 미만 버림 |

할인을 적용하는 계산은 다음과 같다.

```python
best = max((discount.percent for discount in discounts), default=0)
return base_fee(ticket.parked_minutes()) * (100 - best) // 100
```

- `max(...)`의 괄호 안은 제너레이터 식이다(9주차). 할인 목록의 할인율을 하나씩 내준다.
- `default=0`은 목록이 비어 있을 때 돌려줄 값이다. 할인이 없으면 0%다.
- `* (100 - best) // 100`은 할인을 적용하고 원 미만을 버린다. 예전 코드와 같은 식이다.

`Vehicle`의 기본값을 `()`(빈 튜플)로 두는 것은 안전하다. 튜플은 바뀌지 않으므로 6주차의 가변 기본값 문제가 생기지 않는다. 리스트를 기본값으로 쓰려면 `field(default_factory=list)`가 필요하다.

`test_same_as_legacy.py`는 하루 안의 주차 다섯 가지와 차량 네 종류를 조합해 20번 비교한다.

```python
expected = legacy.parking_fee(legacy_class("12가3456"), {"in": entered_at, "out": exited_at})
assert parking_fee(Ticket("12가3456", entered_at, exited_at), discounts) == expected
```

- 예전 코드의 `ElectricCompactCar`는 새 설계의 `(COMPACT, ELECTRIC)`에 해당한다.
- 이런 비교 테스트는 예전 코드를 새 설계로 옮길 때 동작이 같다는 근거가 된다. 2주차의 출력 비교 테스트와 같은 역할이다.

### 따라 하기

1. `parking.py`의 "실습 3" 자리에 위 표의 네 가지를 만든다.

2. 테스트한다.

   ```sh
   python -m pytest -q test_vehicle.py test_same_as_legacy.py
   ```

   `27 passed`가 될 때까지 고친다.

3. 실습 2의 표를 새 설계로 다시 채운다. 성질(할인 종류)이 2, 3, 4개일 때 필요한 클래스 수와 상수 수는 각각 얼마인가?

4. 커밋한다.

   ```sh
   git commit -am "10주차: 상속 대신 할인 객체를 가지는 차량"
   ```

### 확인

- 전기차 할인율을 40%로 바꾸려면 새 설계에서는 몇 곳을 고치는가?
- `test_new_discount_kind_needs_no_new_class`(국가유공자 100%)는 `parking.py`를 고치지 않고 통과한다. 왜 그런가?
- 비교 테스트에 하루를 넘긴 주차를 넣으면 어떻게 되는가? 그 결과는 새 설계가 틀렸다는 뜻인가?

---

## 실습 4. 프로토콜과 다형성 (25분)

### 이론 연결

- 10.5: 동작이 다른 할인은 같은 질문(`rate(ticket)`)에 각자 다른 방법으로 답한다. 쓰는 쪽(`parking_fee`)은 할인의 종류를 묻지 않는다.
- 10.5: 약속은 `Protocol`로 적는다. 상속하지 않아도 모양이 맞으면 따른 것으로 보고, mypy가 검사한다.

### 예제 설명

"주말에 들어온 차는 30% 할인"이 추가된다. 이 할인율은 고정 값이 아니라 주차권의 입차 요일에 따라 정해진다. `FixedDiscount`의 값만 바꿔서는 표현할 수 없다. 모든 할인이 "이 주차권에 몇 % 할인하는가"에 답하는 `rate(ticket)` 메서드를 갖게 하고, 그 약속을 `Discount` 프로토콜로 적는다.

### 코드 설명

테스트가 요구하는 것은 다음과 같다.

| 이름 | 내용 |
|---|---|
| `Discount` | `Protocol`. 메서드 `rate(self, ticket: Ticket) -> int` 하나 |
| `FixedDiscount.rate(ticket)` | 늘 `percent`를 돌려준다 |
| `WeekendDiscount` | 입차가 토·일요일이면 30, 아니면 0. 인자 없이 만들 수 있다 |
| `parking_fee` | `discount.percent` 대신 `discount.rate(ticket)`을 쓴다 |

```python
from typing import Protocol


class Discount(Protocol):
    """이 주차권에 적용할 할인율(%)을 돌려준다. 해당하지 않으면 0이다."""

    def rate(self, ticket: Ticket) -> int: ...
```

- `...`은 "본문 없음"이다. 프로토콜은 모양만 적는다.
- `Ticket`보다 아래에 정의해야 서명에서 `Ticket`을 쓸 수 있다.

`test_discount_policy.py`의 마지막 테스트를 본다.

```python
class FreeParking:
    """parking.py를 고치지 않고 바깥에서 만든 할인. Discount를 상속하지 않는다."""

    name = "무료 행사"

    def rate(self, ticket: Ticket) -> int:
        return 100
```

- `parking.py`를 전혀 모르는 다른 파일에서 만든 클래스인데도 `parking_fee`에 넘길 수 있다. `rate`만 있으면 된다.

요일은 `ticket.entered_at.weekday()`로 얻는다. 토요일이 5, 일요일이 6이다. 5에는 이름을 붙인다(2주차).

### 따라 하기

1. `Discount` 프로토콜을 만든다. `FixedDiscount`에 `rate` 메서드를 더하고, `parking_fee`가 `rate(ticket)`을 쓰게 바꾼다. `Vehicle.discounts`와 `parking_fee`의 타입 힌트도 `Discount`로 바꾼다.

2. 실습 3의 테스트가 그대로 통과하는지 먼저 확인한다.

   ```sh
   python -m pytest -q test_vehicle.py test_same_as_legacy.py
   ```

3. `WeekendDiscount`를 만들고 실습 4의 테스트를 실행한다.

   ```sh
   python -m pytest -q test_discount_policy.py
   ```

4. mypy가 프로토콜을 어떻게 검사하는지 본다. 새 파일 `bad_discount.py`를 만들어 다음을 적고 검사한다.

   ```python
   from parking import Discount, Ticket


   class HolidayDiscount:
       def rates(self, ticket: Ticket) -> int:
           return 20


   discount: Discount = HolidayDiscount()
   ```

   ```sh
   mypy bad_discount.py
   ```

   오류 메시지를 적고, `rates`를 `rate`로 고쳐 다시 검사한다. 확인했으면 파일을 지운다.

5. 전체를 확인하고 커밋한다.

   ```sh
   python -m pytest -q
   mypy parking.py
   git commit -am "10주차: Discount 프로토콜과 주말 할인"
   ```

### 확인

- 주말 할인을 넣기 위해 `parking_fee`를 몇 번 고쳤는가? 다음에 "심야 입차 20%" 할인을 넣으려면 `parking_fee`를 또 고쳐야 하는가?
- `FixedDiscount`가 `Discount`를 상속하지 않았는데도 mypy가 통과하는 이유는 무엇인가? ABC를 썼다면 무엇을 더 적어야 했는가?
- 실습 3에서 처음부터 `rate(ticket)`으로 만들었다면 더 좋았을까? 그때는 주말 할인 요구가 없었다는 점을 고려해 답하라.

---

## 팀 프로젝트 시작 (15분)

[팀 프로젝트 안내](../../PROJECT.md)를 읽고 다음을 한다.

1. 3~4명으로 팀을 만든다.
2. 주제 후보를 두세 개 적고, 안내 문서의 "주제 조건"에 맞는지 따진다.
3. 하나를 골라 주제 제안서(1쪽)를 다음 주 실습 전까지 낸다.

11~14주차 실습의 마지막 20분은 팀 점검에 쓴다.

---

## 정리와 제출 (5분)

다음을 제출한다.

- `parking.py`와 `python -m pytest -q` 결과(테스트 39개 통과)
- 실습 1의 25시간 요금 비교, 실습 2의 계층 그림과 표, 실습 3의 다시 채운 표
- 실습 4의 mypy 오류 메시지
- 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 주차권 | 25% | 불변식을 생성할 때 확인하고, 바꿀 수 없으며, 주차 시간 계산이 한 곳에 있다 |
| 상속 분석 | 15% | 클래스 수 증가와 값 중복을 근거로 설명했다 |
| 합성 | 25% | 할인이 값 객체이고, 차량이 할인을 가지며, 예전 코드와 비교 테스트가 통과한다 |
| 다형성 | 25% | `parking_fee`가 할인 종류를 묻지 않고, 프로토콜로 약속을 적었으며 mypy가 통과한다 |
| 확인 질문 | 10% | |

### 더 해 보기

- 영수증에 "적용 할인: 경차"처럼 이름을 출력하려 한다. `Discount` 프로토콜에 무엇을 더해야 하는가? 프로토콜에 속성을 적는 방법(`@property`)을 찾아 적용해 본다.
- `Vehicle`에 할인 대신 "차종"(`"compact"` 같은 문자열)을 저장하고 `parking_fee`에서 차종별로 분기하는 설계와 비교해, 변경 요청 세 가지(할인율 변경, 새 할인, 할인 중복 허용)에 각각 몇 곳을 고치는지 표로 정리한다.

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week10/solution/`](../../labs/week10/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
