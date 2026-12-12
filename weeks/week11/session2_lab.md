---
title: 11주차 Session 2 (실습) - 주문 처리 클래스 나누기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 11주차 Session 2 (실습, 2시간): 주문 처리 클래스 나누기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md) · [팀 프로젝트 안내](../../PROJECT.md)

## 실습 개요

모든 일을 혼자 하는 예전 `OrderService`(`legacy_orders.py`)를 진단하고, 책임을 나눈 새 설계를 완성한다. 새 설계의 뼈대(`pricing.py`, `orders.py`)는 클래스와 함수의 서명, 약속(프로토콜)까지 준비되어 있다. 학생은 `NotImplementedError` 자리를 채우고, 실습마다 테스트 파일 하나를 통과시킨다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 통과시킬 테스트 | 시간 |
|---|---|---|---|---|
| 준비 | 파일 확인 | | | 5분 |
| 실습 1 | 예전 코드 진단 | 11.1 | (`legacy_check.py`를 두 번 실행) | 15분 |
| 실습 2 | 금액 계산 분리와 배송 방법 확장 | 11.2 | `test_pricing.py` (10개) | 25분 |
| 실습 3 | 쿠폰의 약속 | 11.3 | `test_coupons.py` (15개) | 15분 |
| 실습 4 | 저장소, 메일, 시계 주입하기 | 11.4, 11.5 | `test_order_service.py` (6개) | 30분 |
| 팀 점검 | | | | 20분 |
| 정리 | 제출 | | | 10분 |

## 준비 (5분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week11/starter/
├── legacy_orders.py        예전 코드. 고치지 않는다
├── legacy_check.py         예전 코드의 테스트(실습 1)
├── pricing.py              새 설계: 금액 계산(뼈대)
├── orders.py               새 설계: 주문 처리(뼈대)
├── shop.py                 새 설계를 실제 구현으로 조립해 실행하는 예
├── test_pricing.py         실습 2
├── test_coupons.py         실습 3
└── test_order_service.py   실습 4
```

`legacy_orders.py` 맨 위의 규칙(상품 금액, 쿠폰 두 가지, 배송 세 가지)을 읽어 둔다.

---

## 실습 1. 예전 코드 진단 (15분)

### 이론 연결

- 11.1: 응집도와 결합도로 진단한다. 생성자에 드러나지 않는 숨은 의존(파일, 시계, 화면)이 가장 위험하다.
- 11.2: 책임은 "누가 변경을 요구하는가"(행위자)로 나눈다.

### 예제 설명

예전 코드의 테스트를 두 번 실행해 본다. 그리고 `place_order`가 하는 일을 책임별로 나누어 표로 정리한다. 코드는 고치지 않는다.

### 코드 설명

```python
from legacy_orders import OrderService

BOOK = {"title": "코드 컴플리트 2", "price": 35_000, "quantity": 1}


def test_first_order_gets_id_1():
    service = OrderService()
    assert service.place_order("reader@example.com", [BOOK], "standard") == 1
```

- 주문을 하나 넣으면 번호 1을 받아야 한다는 단순한 테스트다.
- `place_order`는 현재 폴더의 `orders.json`을 읽고 쓴다. 테스트도 그 파일을 쓰게 된다.
- 파일 이름이 `test_`로 시작하지 않으므로 폴더 전체를 테스트할 때는 실행되지 않는다. 이 실습에서만 파일 이름을 지정해 실행한다.

### 따라 하기

1. 같은 명령을 두 번 실행한다.

   ```sh
   cd labs/week11/starter
   python -m pytest -q legacy_check.py
   python -m pytest -q legacy_check.py
   ```

   두 결과와 두 번째 실패 메시지를 적는다. 폴더에 생긴 파일을 확인하고(`ls`, Windows는 `dir`) 그 내용을 열어 본다. 확인했으면 `orders.json`을 지운다.

2. `legacy_orders.py`의 `place_order`를 읽고 아래 표를 채운다.

   | 하는 일 | 해당 줄 | 바뀌는 이유의 예 | 변경을 요구하는 사람 | 숨은 의존 |
   |---|---|---|---|---|
   | 검증 | | | | |
   | 금액 계산 | | | | |
   | 저장 | | | | `orders.json`, 현재 폴더 |
   | 메일 | | | | |

3. "편의점 수령(1,500원)"을 추가하려면 이 코드의 어디를 고쳐야 하는지 줄 번호로 적는다.

### 확인

- 두 번째 실행이 실패한 원인은 무엇인가? 테스트를 반복 가능하게 하려면 테스트가 예전 코드에 대해 무엇을 알아야 하는가? 그것은 11.1의 어떤 결합인가?
- `created_at`에 저장되는 시각을 테스트에서 확인할 수 있는가? 왜 어려운가?

---

## 실습 2. 금액 계산 분리와 배송 방법 확장 (25분)

### 이론 연결

- 11.2 SRP: 금액 계산(영업팀이 바꾸는 것)을 저장·메일과 분리한다. `pricing.py`는 파일도, 메일도, 시계도 모른다.
- 11.2 OCP: 배송 방법은 `Delivery` 약속을 지키는 객체로 만든다. 새 배송 방법은 새 클래스를 더해 넣고, 기존 코드는 고치지 않는다.

### 예제 설명

`pricing.py`의 뼈대에서 `NotImplementedError` 자리를 예전 코드의 규칙대로 채운다. 쿠폰과 배송은 `if` 사슬 대신 객체와 사전(`COUPONS`, `DELIVERIES`)으로 이미 나뉘어 있다. 정액 쿠폰(`FixedAmountCoupon`)은 예전 계산을 그대로 옮겨 두었으니 이번 실습에서는 건드리지 않는다.

### 코드 설명

채울 곳은 여섯 군데다.

| 이름 | 할 일 |
|---|---|
| `subtotal(items)` | 단가 × 수량의 합 |
| `NoCoupon.apply(amount)` | 금액을 그대로 |
| `PercentCoupon.apply(amount)` | `percent`% 할인, 원 미만 버림 |
| `StandardDelivery.fee(amount)` | `FREE_SHIPPING_FROM` 이상이면 0, 아니면 `STANDARD_FEE` |
| `FlatDelivery.fee(amount)` | 늘 `flat_fee` |
| `order_total(items, coupon, delivery)` | 쿠폰 적용 후 금액 + 그 금액에 대한 배송비 |

`Item`은 상품 한 줄을 나타내는 값 객체다. 예전 코드의 사전 `{"title": ..., "price": ..., "quantity": ...}`을 대신한다.

`test_pricing.py`의 마지막 테스트가 OCP를 확인한다.

```python
class ConvenienceStorePickup:
    """pricing.py를 고치지 않고 바깥에서 더한 배송 방법."""

    def fee(self, amount: int) -> int:
        return 1_500


def test_new_delivery_needs_no_change_in_pricing():
    assert order_total(BOOKS, NoCoupon(), ConvenienceStorePickup()) == 60_500
```

이 테스트를 통과시키기 위해 `pricing.py`에 편의점 수령에 대한 코드를 넣어서는 안 된다. `order_total`이 배송 방법의 종류를 묻지 않으면 저절로 통과한다.

### 따라 하기

1. 여섯 군데를 채운다.

2. 테스트한다.

   ```sh
   python -m pytest -q test_pricing.py
   ```

   `10 passed`가 될 때까지 고친다.

3. 예전 코드와 결과를 비교한다. 같은 주문(35,000원짜리 책 1권, 12,000원짜리 책 2권, express)의 결제 금액을 두 방식으로 계산해 같은지 확인한다.

   ```sh
   python -c "from pricing import *; print(order_total([Item('a', 35000, 1), Item('b', 12000, 2)], NoCoupon(), DELIVERIES['express']))"
   ```

   예전 코드는 실행하면 `orders.json`을 만드므로, 이번에는 코드를 읽고 손으로 계산한다.

4. 커밋한다.

   ```sh
   git add pricing.py
   git commit -m "11주차: 금액 계산을 pricing.py로 분리"
   ```

### 확인

- 실습 1의 3번(편의점 수령 추가)을 새 설계에서 다시 답한다. 어느 파일을 고치는가?
- `pricing.py`의 테스트를 쓰면서 파일, 메일, 시계 걱정을 했는가? 예전 코드의 금액 계산만 시험하려면 무엇이 필요했는가?
- "배송비를 상품 무게로 계산한다"는 요구가 오면 지금의 `Delivery.fee(amount)` 약속으로 충분한가? 11.2의 "모든 변경에 닫힐 수는 없다"에 비추어 답하라.

---

## 실습 3. 쿠폰의 약속 (15분)

### 이론 연결

- 11.3: 하위 타입은 상위 타입의 약속(사후 조건)을 약화하면 안 된다. 약속은 모든 구현에 같은 테스트를 돌려 확인한다.

### 예제 설명

`Coupon` 프로토콜의 docstring에 약속이 적혀 있다. "apply(amount)의 결과는 0 이상이고 amount 이하다." 모든 쿠폰에 이 약속을 시험하는 테스트를 돌린다. 예전 코드에서 그대로 옮긴 정액 쿠폰이 약속을 지키는지 본다.

### 코드 설명

```python
ALL_COUPONS = [NoCoupon(), *COUPONS.values()]
AMOUNTS = [0, 1_000, 4_999, 5_000, 30_000]


@pytest.mark.parametrize("amount", AMOUNTS)
@pytest.mark.parametrize("coupon", ALL_COUPONS, ids=repr)
def test_coupon_keeps_its_promise(coupon, amount):
    discounted = coupon.apply(amount)
    assert 0 <= discounted <= amount
```

- `*COUPONS.values()`는 사전의 값들을 목록 안에 펼쳐 넣는다. `COUPONS`에 새 쿠폰을 넣으면 이 테스트가 자동으로 그 쿠폰도 검사한다.
- `parametrize`를 두 번 겹치면 두 목록의 모든 조합(쿠폰 3 × 금액 5 = 15)을 시험한다.
- `ids=repr`은 테스트 이름에 쿠폰의 표현(`FixedAmountCoupon(amount_off=5000)`)을 넣어, 실패했을 때 어느 쿠폰인지 보이게 한다.
- 금액에 0과 할인액 바로 아래(4,999), 할인액(5,000)이 있다. 4주차의 경계값이다.

### 따라 하기

1. 실행한다.

   ```sh
   python -m pytest -q test_coupons.py
   ```

   실패한 테스트의 이름(쿠폰과 금액)을 모두 적는다.

2. 이 쿠폰을 쓴 3,000원짜리 주문의 결제 금액을 배송 방법별(standard, pickup)로 계산해 본다.

   ```sh
   python -c "from pricing import *; c = COUPONS['MINUS5000']; print(order_total([Item('a', 3000, 1)], c, DELIVERIES['standard']), order_total([Item('a', 3000, 1)], c, DELIVERIES['pickup']))"
   ```

3. `FixedAmountCoupon.apply`가 약속을 지키도록 고친다. 다시 실행해 `15 passed`를 확인하고, 2번 명령도 다시 실행한다.

4. 커밋한다.

   ```sh
   git commit -am "11주차: 정액 쿠폰이 0원 아래로 내려가지 않게 수정"
   ```

### 확인

- 2번에서 나온 두 금액은 각각 무엇이 이상한가? `order_total`의 잘못인가, 쿠폰의 잘못인가?
- mypy는 이 문제를 찾을 수 있었는가? 왜 그런가?
- 고치는 방법으로 "음수 대신 `ValueError`를 던진다"를 택하면 약속은 지켜지는가? (11.3의 확인 질문)

---

## 실습 4. 저장소, 메일, 시계 주입하기 (30분)

### 이론 연결

- 11.4 ISP: `OrderService`가 의존하는 약속(`OrderStore`, `Mailer`, `Clock`)은 각각 메서드 한두 개로 작다.
- 11.4 DIP: `OrderService`는 JSON 파일, 화면, 컴퓨터 시계를 모른다. 약속에만 의존하고, 실제 구현은 생성자로 받는다.
- 11.5: 테스트는 가짜 저장소, 스파이 발송기, 고정 시계를 넘긴다. 몇 번을 실행해도 결과가 같다.

### 예제 설명

`orders.py`의 `OrderService.place_order`를 채운다. 생성자는 이미 저장소, 발송기, 시계를 받아 두고 있다. 실습 1에서 예전 테스트가 두 번째 실행에서 실패했던 것과 달리, 새 테스트는 몇 번을 실행해도 통과하는지 확인한다. 마지막으로 `shop.py`로 실제 구현을 조립해 실행한다.

### 코드 설명

`place_order`가 할 일은 다음 순서다.

1. 상품이 없으면 `ValueError`를 던진다. 이때는 저장도 메일도 하지 않는다.
2. `Order`를 만든다. 번호는 `self.store.next_id()`, 금액은 `order_total(...)`, 시각은 `self.clock.now()`, 상품은 `tuple(items)`로 바꿔 넣는다(`Order`는 바꿀 수 없는 값 객체이므로 목록 대신 튜플).
3. `self.store.save(order)`로 저장한다.
4. `self.mailer.send(받는 사람, 제목, 본문)`으로 메일을 보낸다. 제목에는 `주문 N번`, 본문에는 `결제 금액: 39,000원`처럼 천 단위 쉼표를 넣은 금액을 쓴다(테스트가 이 두 가지를 확인한다).
5. 만든 `Order`를 돌려준다.

`order_total`을 쓰려면 `orders.py` 맨 위의 `from pricing import ...`에 `order_total`을 더한다.

테스트의 가짜들은 다음과 같다.

```python
class InMemoryOrderStore:
    """파일 대신 리스트에 저장하는 가짜 저장소."""

    def __init__(self):
        self.orders = []

    def next_id(self):
        return len(self.orders) + 1

    def save(self, order):
        self.orders.append(order)


class FakeMailer:
    """보내지 않고 보낸 내용만 기록하는 가짜 발송기."""

    def __init__(self):
        self.sent = []

    def send(self, to, subject, body):
        self.sent.append((to, subject, body))


class FixedClock:
    """늘 같은 시각을 알려 주는 가짜 시계."""

    def now(self):
        return FIXED_TIME
```

- 셋 다 `OrderStore`, `Mailer`, `Clock`을 상속하지 않는다. 메서드 모양만 맞으면 된다(10주차 프로토콜).
- 픽스처(`store`, `mailer`, `service`)가 테스트마다 새로 만들어진다. 테스트끼리 저장된 주문을 공유하지 않는다.

마지막 테스트는 `unittest.mock.Mock`을 쓴다.

```python
mailer = Mock()
OrderService(store, mailer, FixedClock()).place_order(...)
mailer.send.assert_called_once()
call = mailer.send.call_args
recipient = call.kwargs.get("to") or call.args[0]
```

- `Mock()`은 어떤 메서드든 부를 수 있는 객체다. 불린 기록을 남긴다.
- `assert_called_once()`는 `send`가 정확히 한 번 불렸는지 확인한다.
- `call_args`는 마지막 호출의 인자다. 위치 인자(`args`)와 키워드 인자(`kwargs`)를 따로 기록하므로, 테스트는 두 경우를 모두 본다.

### 따라 하기

1. `place_order`를 채운다.

2. 테스트를 **세 번** 연속 실행한다. 매번 같은 결과인지 확인한다.

   ```sh
   python -m pytest -q test_order_service.py
   python -m pytest -q test_order_service.py
   python -m pytest -q test_order_service.py
   ```

3. 메일을 위치 인자로 보내는 방식(`send(email, subject, body)`)과 키워드 인자로 보내는 방식(`send(to=email, subject=..., body=...)`) 중 하나로 바꿔 테스트를 돌려 본다. 어느 테스트가 영향을 받을 수 있는지, 그 테스트가 왜 두 방식을 모두 받도록 쓰였는지 적는다.

4. 실제 구현으로 조립해 실행한다.

   ```sh
   python shop.py
   python shop.py
   ```

   두 번째 실행의 주문 번호가 어떻게 되는지 보고, `shop_orders.json`을 열어 본다. 확인했으면 지운다.

5. 전체를 확인하고 커밋한다.

   ```sh
   python -m pytest -q
   mypy pricing.py orders.py shop.py
   git commit -am "11주차: OrderService에 저장소, 메일, 시계를 주입"
   ```

### 확인

- 2번과 실습 1의 1번을 비교한다. 무엇이 달라졌기 때문에 반복 가능해졌는가?
- `shop.py`를 두 번 실행하면 번호가 이어진다. 이것은 결함인가? 테스트와 실제 실행이 다르게 동작하는 것이 왜 괜찮은가?
- 실습의 가짜 네 가지(`InMemoryOrderStore`, `FakeMailer`, `FixedClock`, `Mock()`)를 11.5의 표(가짜, 스텁, 스파이, 목)에 하나씩 대응시켜라.
- "주문이 저장되기 전에는 메일을 보내지 않는다"를 시험하고 싶다. 어떤 테스트 대역이 필요한가?

---

## 팀 점검 (20분)

[팀 프로젝트 안내](../../PROJECT.md)의 11주차 점검 항목을 준비해 보여 준다.

- 주제 제안서(제출했는지 확인)
- 모듈 구조 초안: 모듈마다 맡는 일과 "변경을 요구하는 사람"을 한 줄씩
- 테스트 10개 이상
- 오늘 배운 원칙으로 자기 설계를 점검한 한 문단: 숨은 의존은 없는가, 한 모듈이 여러 사람의 요구로 바뀌지 않는가

---

## 정리와 제출 (10분)

다음을 제출한다.

- `pricing.py`, `orders.py`와 `python -m pytest -q` 결과(31개 통과)
- 실습 1의 진단 표와 두 번 실행한 결과
- 실습 3의 실패 목록과 2번 계산 결과
- 실습 4의 세 번 실행 결과와 `shop.py` 실행 결과
- 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 진단 | 15% | 책임, 행위자, 숨은 의존을 근거와 함께 구분했다 |
| SRP와 OCP | 25% | `pricing.py`가 저장·메일·시각을 모르고, 새 배송 방법이 기존 코드 수정 없이 동작한다 |
| LSP | 20% | 약속을 어긴 쿠폰을 테스트로 찾고, 약속을 지키게 고쳤다 |
| DIP와 테스트 대역 | 30% | `OrderService`가 약속에만 의존하고, 테스트가 반복 가능하며, 조립이 한곳에 있다 |
| 확인 질문 | 10% | |

### 더 해 보기

- 문자 메시지 발송기 `SmsSender`를 만들어 메일과 함께 보내게 한다. `OrderService`를 고치지 않고 할 수 있는 방법이 있는가? (힌트: 여러 발송기를 하나처럼 보이게 하는 객체. 13주차의 Composite 패턴이다.)
- `JsonOrderStore`를 시험하는 테스트를 `tmp_path`로 쓴다(4주차). 가짜 저장소로 시험한 `OrderService` 테스트와 무엇이 다른가?

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week11/solution/`](../../labs/week11/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
