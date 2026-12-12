---
title: 10주차 Session 1 (이론) - 객체지향 핵심: 캡슐화, 상속과 합성, 다형성
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 10주차 Session 1 (이론, 2시간): 객체지향 핵심

[교재 안내](../../TEXTBOOKS.md) · [Session 2 (실습)](session2_lab.md) · [이전: 9주차](../week09/session1_theory.md) · [다음: 11주차](../week11/session1_theory.md)

## 이 세션에서 배우는 것

3부(설계와 디자인 패턴)의 첫 주다. 1~9주에는 함수와 모듈 단위로 코드를 다뤘다. 이번 주는 **자료와 그 자료를 다루는 동작을 하나로 묶는** 클래스를 다룬다. 그리고 클래스끼리 관계를 맺는 두 방법, 상속과 합성 중 무엇을 언제 쓰는지 따진다.

- 클래스를 추상 데이터 타입으로 설계하고, 자료와 동작을 함께 둔다
- 생성할 때 불변식을 확인하고, 만든 뒤 바꿀 수 없는 값 객체를 만든다
- 상속이 맞는 경우와, 조합이 늘어날 때 상속이 무너지는 이유를 설명한다
- 상속 대신 합성으로 변하는 부분을 분리한다
- 조건문 대신 다형성을 쓰고, `Protocol`로 인터페이스를 적어 mypy가 검사하게 한다

## 교재 범위

| 책 | 범위 | 이 세션에서 쓰는 내용 |
|---|---|---|
| CC (Code Complete 2판) | 6.1~6.3 | 추상 데이터 타입, 좋은 클래스 인터페이스, 포함(has-a)과 상속(is-a) |
| HFDP (Head First Design Patterns 2판) | 1장 앞부분 | 오리 예제: 상속의 문제, 변하는 부분 분리, 인터페이스에 맞춰 프로그래밍, 상속보다 합성 |
| FP (Fluent Python 2판) | 5장 | dataclass |
| FP | 13~14장 | 프로토콜과 추상 기반 클래스, 상속의 득실 |
| FP | 22장 | 프로퍼티(필요한 부분만) |

## 시간 배분 (100분)

| 구간 | 내용 | 시간 |
|---|---|---|
| 10.1 | 클래스와 추상 데이터 타입 | 20분 |
| 10.2 | 캡슐화와 불변식 | 20분 |
| 10.3 | 상속: 맞는 경우와 무너지는 경우 | 20분 |
| (쉬는 시간) | | |
| 10.4 | 합성: 변하는 부분을 가진다 | 20분 |
| 10.5 | 다형성과 인터페이스 | 20분 |

## 이 세션의 공통 예제

주차장 요금 계산이다. 요금은 처음 30분 1,000원, 이후 10분마다 500원, 한 번에 최대 20,000원이다. 할인은 경차 50%, 전기차 30%이고, 여러 할인에 해당하면 가장 큰 것 하나만 적용한다. 예전 코드(`legacy_parking.py`)는 차량 종류를 상속으로 나타낸다.

```python
class Car:
    def discount_rate(self):
        return 0

class CompactCar(Car):
    def discount_rate(self):
        return 50

class ElectricCar(Car):
    def discount_rate(self):
        return 30

class ElectricCompactCar(CompactCar):
    def discount_rate(self):
        return max(super().discount_rate(), 30)


def parking_fee(car, ticket):
    """ticket은 {"in": 입차 시각, "out": 출차 시각} 사전이다."""
    minutes = (ticket["out"] - ticket["in"]).seconds // 60
    ...
```

여기에 "장애인 차량 80% 할인"과 "주말에 들어온 차 30% 할인"이 추가될 예정이다. 이론 시간에는 이 코드의 구조를 따져 보고, 실습 시간에 새 설계(`parking.py`)를 만든다.

---

## 10.1 클래스와 추상 데이터 타입 (20분)

**핵심 질문**: 주차권을 사전 `{"in": ..., "out": ...}`으로 나타내는 것과 클래스로 나타내는 것은 무엇이 다른가?

### 자료와 동작이 흩어지면

예전 코드에서 주차권은 사전이다. 주차 시간을 계산하는 코드는 `parking_fee` 안에 있다.

```python
minutes = (ticket["out"] - ticket["in"]).seconds // 60
```

이 계산이 필요한 곳이 늘어나면(영수증 출력, 장기 주차 알림, 통계) 같은 계산이 여러 곳에 복사된다. 그리고 이 한 줄에는 결함이 있다. `timedelta.seconds`는 **하루를 뺀 나머지 초**만 돌려준다. 25시간 주차하면 1시간으로 계산한다. 복사된 곳마다 같은 결함이 퍼져 있거나, 일부만 고쳐져 있을 것이다.

### 추상 데이터 타입

CC 6.1은 클래스를 **추상 데이터 타입**(ADT), 즉 "자료와 그 자료에 대한 연산을 묶은 것"으로 설명한다. 주차권이라면 다음과 같다.

| 자료 | 연산 |
|---|---|
| 차량 번호, 입차 시각, 출차 시각 | 주차한 시간(분)을 구한다 |

```python
@dataclass(frozen=True)
class Ticket:
    plate: str
    entered_at: datetime
    exited_at: datetime

    def parked_minutes(self) -> int:
        return int((self.exited_at - self.entered_at).total_seconds()) // 60
```

CC 6.1이 드는 추상 데이터 타입의 이점은 다음과 같다.

- **구현 세부를 숨긴다.** 쓰는 쪽은 `ticket.parked_minutes()`만 알면 된다. `.seconds`와 `.total_seconds()`의 차이는 이 클래스 안의 사정이다.
- **변경의 영향이 한곳에 머문다.** 계산 규칙이 바뀌면(예: 초 단위 올림) 이 메서드만 고친다.
- **올바름을 확인하기 쉽다.** 시험할 곳이 한 곳이다.
- **코드가 문제 영역의 말로 읽힌다.** `ticket["out"] - ticket["in"]` 대신 `ticket.parked_minutes()`라고 읽는다.

### dataclass

`@dataclass`는 필드 목록을 적으면 생성자(`__init__`), 출력 표현(`__repr__`), 비교(`__eq__`)를 만들어 준다(FP 5장). 2주차의 `Loan`, 3주차의 `Course`가 이미 dataclass였다. 이번 주에는 여기에 **동작**(메서드)과 **규칙**(불변식)을 더한다.

**교재**: CC 6.1, FP 5장

**확인 질문**: 2주차 도서관 보고서의 `overdue_days(loan, member, today)`는 함수였다. 이것을 `Loan`의 메서드로 옮긴다면 서명은 어떻게 되는가? 옮기지 않는 편이 나은 이유가 있다면 무엇인가?

---

## 10.2 캡슐화와 불변식 (20분)

**핵심 질문**: 출차 시각이 입차 시각보다 앞선 주차권을 누군가 만들었다. 이 잘못은 어디서 막아야 하는가?

### 불변식은 생성할 때 확인한다

3주차에서 불변식을 "언제나 참이어야 하는 것"이라고 했다. 주차권의 불변식은 "차량 번호가 있고, 출차는 입차보다 앞서지 않는다"이다. 이것을 쓰는 쪽(요금 계산, 영수증)마다 확인하게 하면 어딘가에서 빠뜨린다. **만들 때 한 번** 확인하면, 일단 만들어진 주차권은 언제나 올바르다고 믿을 수 있다.

```python
    def __post_init__(self) -> None:
        if not self.plate:
            raise ValueError("차량 번호가 비어 있다")
        if self.exited_at < self.entered_at:
            raise ValueError(f"출차 시각이 입차 시각보다 앞선다: {self.entered_at} → {self.exited_at}")
```

`__post_init__`은 dataclass가 만든 생성자가 끝난 직후에 불리는 메서드다. 여기서 예외를 던지면 객체가 만들어지지 않는다. 3주차의 바리케이드를 클래스 하나 크기로 만든 셈이다.

### 만든 뒤 바꿀 수 없게 한다

불변식을 생성할 때 확인해도, 만든 뒤 `ticket.exited_at = ...`로 바꿀 수 있다면 소용이 없다. `@dataclass(frozen=True)`는 만든 뒤 필드를 바꾸려 하면 `FrozenInstanceError`를 낸다.

| 종류 | 성질 | 예 |
|---|---|---|
| 값 객체 | 값이 같으면 같은 것이다. 바꾸지 않고, 다른 값이 필요하면 새로 만든다 | 주차권, 할인(경차 50%), 금액, 날짜 |
| 엔티티 | 값이 바뀌어도 같은 것이다. 식별자로 구별한다 | 회원(이름이 바뀌어도 같은 회원), 계좌 |

값 객체는 바뀌지 않으므로 여러 곳에서 공유해도 안전하다. 6주차의 결함(가변 기본값 `stock={}`을 여러 호출이 공유)은 바뀌는 객체를 공유해서 생긴 문제였다.

### 좋은 클래스 인터페이스

CC 6.2는 좋은 인터페이스의 조건으로 다음을 든다.

- **일관된 추상화**: 클래스의 공개 메서드가 모두 같은 수준의 개념을 다룬다. `Ticket`에 `parked_minutes()`는 어울리지만 `send_sms()`는 어울리지 않는다.
- **접근 최소화**: 바깥에 꼭 필요한 것만 공개한다. Python에는 접근 제한 키워드가 없고, 이름 앞에 밑줄(`_cache`)을 붙여 "내부용"이라고 알리는 관례를 쓴다.
- **자료를 그대로 드러내지 않기**: 계산으로 얻는 값은 메서드나 프로퍼티로 제공해, 나중에 저장 방식을 바꿔도 쓰는 쪽이 영향받지 않게 한다.

프로퍼티(`@property`)를 쓰면 메서드를 속성처럼 읽게 할 수 있다(FP 22장). `ticket.parked_minutes()` 대신 `ticket.parked_minutes`로 쓰게 하는 식이다. 계산 비용이 크거나 매번 결과가 달라질 수 있는 것은 메서드로 두는 편이 정직하다.

**교재**: CC 6.2, FP 5장(`frozen`), 22장(프로퍼티)

**확인 질문**: `Ticket`을 `frozen`으로 만들면 "출차 처리"(출차 시각을 나중에 채우기)는 어떻게 해야 하는가? 입차 때와 출차 때 서로 다른 객체가 필요한가?

---

## 10.3 상속: 맞는 경우와 무너지는 경우 (20분)

**핵심 질문**: 경차이면서 전기차인 차는 어느 클래스를 상속해야 하는가?

### 상속은 is-a 관계다

CC 6.3은 상속을 "is-a" 관계를 나타낼 때만 쓰라고 한다. 하위 클래스는 상위 클래스가 쓰이는 모든 곳에서 그대로 쓰일 수 있어야 한다(리스코프 치환 원칙, 11주차). `CompactCar`는 `Car`다. 여기까지는 문제가 없다.

### 조합이 늘어나면 클래스가 폭발한다

예전 코드는 차량의 성질(경차인가, 전기차인가)을 클래스 계층으로 나타냈다. 성질이 두 가지면 조합은 네 가지다.

```
Car
├── CompactCar
│   └── ElectricCompactCar
└── ElectricCar
```

장애인 차량 할인이 추가되면 성질이 세 가지, 조합은 2³ = 8가지가 된다. `DisabledCar`, `DisabledCompactCar`, `DisabledElectricCar`, `DisabledElectricCompactCar`를 더 만들어야 한다. 성질이 하나 늘 때마다 클래스 수가 두 배가 된다.

HFDP 1장의 오리 예제가 같은 문제를 다룬다. 모든 오리가 `Duck`을 상속하고 `fly()`를 물려받게 했더니, 고무 오리까지 날게 되었다. 하위 클래스마다 `fly()`를 덮어쓰기 시작하면 같은 코드가 여기저기 복사된다.

### 상속의 다른 문제

- **다중 상속의 모호함**: `ElectricCompactCar`가 `CompactCar`와 `ElectricCar`를 둘 다 상속하면 `discount_rate()`는 어느 쪽 것을 쓰는가? Python은 정해진 순서(MRO)로 고르지만, 읽는 사람이 따라가기 어렵다. 예전 코드가 `CompactCar` 하나만 상속하고 30을 직접 적은 이유다. 그래서 전기차 할인율이 바뀌면 두 곳을 고쳐야 한다.
- **상위 클래스에 묶인다**: 하위 클래스는 상위 클래스의 구현 세부에 의존한다. 상위 클래스를 고치면 하위 클래스가 예상치 못하게 깨질 수 있다(FP 14장).
- **실행 중에 바꿀 수 없다**: 차가 전기차로 개조되어도 그 객체의 클래스를 바꿀 수 없다.

CC 6.3은 상속 계층을 깊게 만들지 말고, 상속을 쓸 때는 그것을 위해 설계하고 문서로 남기라고 한다.

**교재**: CC 6.3, HFDP 1장(오리 예제), FP 14장

**확인 질문**: 상속이 잘 맞는 예를 하나 들어라. 그 예에서 "조합이 늘어나는" 일이 생길 가능성은 얼마나 되는가?

---

## 10.4 합성: 변하는 부분을 가진다 (20분)

**핵심 질문**: 차량마다 다른 것은 정확히 무엇인가? 그것을 클래스가 아니라 다른 방법으로 나타낼 수 있는가?

### 변하는 부분을 분리한다

HFDP 1장의 첫 설계 원칙은 "바뀌는 부분을 찾아내고, 바뀌지 않는 부분과 분리하라"이다. 주차 요금에서 바뀌지 않는 것은 기본 요금 계산과 "가장 큰 할인 하나만 적용"이라는 규칙이다. 차량마다 다른 것은 **어떤 할인을 받는가**이다.

### has-a로 나타낸다

CC 6.3은 상속(is-a)보다 포함(has-a)을 먼저 생각하라고 한다. "경차는 차의 한 종류다" 대신 "이 차는 경차 할인을 가진다"로 바꾼다.

```python
@dataclass(frozen=True)
class FixedDiscount:
    name: str
    percent: int

COMPACT = FixedDiscount("경차", 50)
ELECTRIC = FixedDiscount("전기차", 30)
DISABLED = FixedDiscount("장애인", 80)

@dataclass(frozen=True)
class Vehicle:
    plate: str
    discounts: tuple[FixedDiscount, ...] = ()

Vehicle("44라4444", (COMPACT, ELECTRIC))       # 경차이면서 전기차
Vehicle("55마5555", (COMPACT, ELECTRIC, DISABLED))
```

여덟 가지 조합이 클래스 여덟 개가 아니라 **값의 조합**이 되었다. 할인 종류가 하나 늘어도 상수 하나를 더하면 된다. 이것이 HFDP 1장의 "상속보다 합성을 쓰라"이다.

### 차이가 값뿐이면 클래스를 만들지 않는다

경차, 전기차, 장애인 할인은 **할인율이라는 값만** 다르다. 동작은 같다. 이럴 때는 하위 클래스 세 개가 아니라 클래스 하나의 객체 세 개로 충분하다. 클래스를 새로 만들어야 하는 것은 **동작**이 다를 때다. 다음 구간에서 그런 경우를 본다.

### 합성의 비용

- 객체를 조립하는 코드가 필요하다. `Vehicle("44라4444", (COMPACT, ELECTRIC))`처럼 어딘가에서 부품을 골라 넣어야 한다. 12주차의 생성 패턴이 이 조립을 다룬다.
- 간접 단계가 하나 늘어난다. 할인율을 알려면 차량에서 할인 목록으로 한 번 더 들어가야 한다.

**교재**: HFDP 1장(설계 원칙 1, 3), CC 6.3

**확인 질문**: 3주차 수강 신청의 `Course`에 "온라인 강의는 정원 제한 없음" 규칙이 생긴다면 `OnlineCourse(Course)`를 만들겠는가, 다른 방법을 쓰겠는가?

---

## 10.5 다형성과 인터페이스 (20분)

**핵심 질문**: "주말에 들어온 차 30% 할인"은 차량의 성질이 아니다. 이 할인을 기존 구조에 어떻게 넣는가?

### 동작이 다른 할인

주말 할인은 할인율이 고정이 아니라 **주차권(입차 요일)에 따라** 정해진다. 동작이 다르므로 `FixedDiscount`의 값만 바꿔서는 표현할 수 없다. 조건문으로 처리하면 다음과 같다.

```python
def parking_fee(ticket, discounts):
    rates = []
    for discount in discounts:
        if discount.kind == "fixed":
            rates.append(discount.percent)
        elif discount.kind == "weekend":
            rates.append(30 if ticket.entered_at.weekday() >= 5 else 0)
    ...
```

할인 종류가 늘 때마다 `parking_fee`의 `elif`가 늘어난다. 할인을 쓰는 곳이 여러 군데라면 그 모든 곳에 같은 분기가 생긴다.

### 다형성: 각 객체가 자기 방식으로 답한다

모든 할인이 같은 질문 "이 주차권에 몇 % 할인하는가?"에 답하게 하고, 답하는 방법은 각 클래스가 정한다.

```python
class FixedDiscount:
    def rate(self, ticket: Ticket) -> int:
        return self.percent

class WeekendDiscount:
    def rate(self, ticket: Ticket) -> int:
        return self.percent if ticket.entered_at.weekday() >= SATURDAY else 0


def parking_fee(ticket, discounts):
    best = max((discount.rate(ticket) for discount in discounts), default=0)
    ...
```

`parking_fee`는 할인의 종류를 묻지 않는다. `discount.rate(ticket)`을 부르면 객체의 실제 클래스에 따라 다른 코드가 실행된다. 이것이 다형성이다. 새 할인이 생겨도 `rate`를 가진 클래스 하나를 더하면 되고, `parking_fee`는 고치지 않는다. HFDP 1장의 두 번째 설계 원칙 "구현이 아니라 인터페이스에 맞춰 프로그래밍하라"가 이것이다.

### Python에서 인터페이스를 적는 세 가지 방법

| 방법 | 모양 | 특징 |
|---|---|---|
| 덕 타이핑 | 아무것도 적지 않는다. `rate`가 있으면 쓴다 | 가장 가볍다. 약속이 코드에 없어 실수를 실행해야 안다 |
| 추상 기반 클래스(ABC) | `class Discount(ABC)`와 `@abstractmethod` | 상속해야 한다. 빠진 메서드가 있으면 객체를 만들 때 실패한다 |
| 프로토콜(`Protocol`) | `class Discount(Protocol)`에 메서드 서명만 적는다 | 상속할 필요가 없다. 모양이 맞으면 따른 것으로 본다. mypy가 검사한다 |

```python
from typing import Protocol

class Discount(Protocol):
    def rate(self, ticket: Ticket) -> int: ...
```

`FixedDiscount`와 `WeekendDiscount`는 `Discount`를 상속하지 않는다. 그래도 `rate(ticket) -> int`가 있으므로 `Discount`로 쓸 수 있다. 이것을 구조적 타이핑이라 한다(FP 13장). 메서드 이름을 `rates`로 잘못 쓰면 mypy가 알려 준다.

```
error: Incompatible types in assignment (expression has type "HolidayDiscount", variable has type "Discount")  [assignment]
```

### 다형성이 필요 없는 곳

10.4에서 본 것처럼 차이가 **값**뿐이면 클래스 하나와 값 여러 개로 충분하다. 차이가 **동작**일 때 다형성을 쓴다. 모든 조건문을 다형성으로 바꿀 필요는 없다. 분기가 한 곳에만 있고 늘어날 가능성이 낮으면 조건문이 더 읽기 쉽다. 15주차에 "과잉 설계"로 다시 다룬다.

**교재**: HFDP 1장(설계 원칙 2), FP 13장(프로토콜과 ABC)

**확인 질문**: "심야(22시~7시)에 들어온 차 20% 할인"을 추가하려면 무엇을 만들고 무엇을 고치는가? `parking_fee`를 고쳐야 하는가?

---

## 정리

| 구간 | 한 문장 요약 | Session 2에서 하는 일 |
|---|---|---|
| 10.1 | 자료와 그 자료를 다루는 동작을 한 클래스에 둔다 | 실습 1: `Ticket`과 `parked_minutes` |
| 10.2 | 불변식은 생성할 때 확인하고, 값 객체는 바꿀 수 없게 한다 | 실습 1: `__post_init__`, `frozen` |
| 10.3 | 성질의 조합을 상속으로 나타내면 클래스가 폭발한다 | 실습 2: 계층 분석 |
| 10.4 | 변하는 부분을 객체로 가진다. 차이가 값뿐이면 클래스를 만들지 않는다 | 실습 3: `FixedDiscount`, `Vehicle` |
| 10.5 | 동작이 다르면 다형성으로, 약속은 `Protocol`로 적는다 | 실습 4: `Discount`, `WeekendDiscount` |

## 읽을거리

- CC 6장. 이번 주 필수.
- HFDP 1장. 이번 주와 14주에 함께 쓴다. 이번 주에는 오리 예제의 "상속의 문제"와 설계 원칙 세 가지까지 읽는다.
- FP 13장의 프로토콜 부분. 선택.
