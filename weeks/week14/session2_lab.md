---
title: 14주차 Session 2 (실습) - 주문 처리에 행위 패턴 적용하기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 14주차 Session 2 (실습, 2시간): 주문 처리에 행위 패턴 적용하기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md) · [팀 프로젝트 안내](../../PROJECT.md)

## 실습 개요

온라인 서점의 주문 처리 네 군데를 행위 패턴으로 고친다. 네 모듈은 서로 독립적이므로 실습 순서를 바꾸어도 된다. 파일마다 지금의 코드와 새 설계의 뼈대가 함께 들어 있다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 통과시킬 테스트 | 시간 |
|---|---|---|---|---|
| 준비 | 파일 확인, 처음 상태 | | | 5분 |
| 실습 1 | 하위 클래스 할인을 전략으로 | 14.1, 14.2 | `test_promotions.py` (12개) | 20분 |
| 실습 2 | 주문 상태 | 14.3 | `test_lifecycle.py` (22개) | 25분 |
| 실습 3 | 재입고 알림 | 14.4 | `test_restock.py` (5개) | 20분 |
| 실습 4 | 되돌릴 수 있는 관리자 작업 | 14.5 | `test_commands.py` (9개) | 20분 |
| 팀 점검 | | | | 20분 |
| 정리 | 제출 | | | 10분 |

## 준비 (5분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week14/starter/
├── orders.py         실습 1: 주문과 할인
├── lifecycle.py      실습 2: 주문 진행 상태
├── restock.py        실습 3: 재입고와 그에 반응하는 세 객체
├── catalog.py        실습 4: 상품 목록과 관리자 작업
└── test_*.py         실습마다 하나
```

```sh
cd labs/week14/starter
python -m pytest -q
```

`27 failed, 21 passed`다. 통과하는 21개는 실습 1의 "할인 없는 주문" 하나와 실습 2의 상태 전이 표 테스트 20개 중 19개, 환불 테스트 하나다. 이것들은 끝까지 통과해야 한다.

---

## 실습 1. 하위 클래스 할인을 전략으로 (20분)

### 이론 연결

- 14.2: 지금의 `Order.due()`는 템플릿 메서드이고, 할인(`discount`)은 하위 클래스가 재정의하는 훅이다.
- 14.1: 할인을 "주문을 받아 할인액을 돌려주는 함수"(전략)로 바꾸고, `Order`가 그 함수를 받아 두게 한다(상속에서 합성으로).
- 14.1: 전략을 고르는 일(`best_promo`)도 전략이다.

### 예제 설명

할인은 세 가지다. 골드 회원 5%, 같은 상품 10개 이상이면 그 상품 금액의 10%, 서로 다른 상품 5종 이상이면 전체 7%. 지금은 할인마다 `Order`의 하위 클래스가 있다. 함수 세 개와 `best_promo`를 채우고, `Order`가 할인 함수를 받게 바꾼 뒤, 하위 클래스를 지운다.

### 코드 설명

```python
Promotion = Callable[["Order"], int]  # 할인 전략: 주문을 받아 할인액(원)을 돌려주는 함수


class Order:
    def discount(self) -> int:
        """할인액. 하위 클래스가 재정의하는 훅이다. 기본은 할인 없음."""
        return 0

    def due(self) -> int:
        """결제 금액 = 상품 금액 - 할인액. 할인액은 상품 금액을 넘지 않는다."""
        return self.subtotal() - min(self.discount(), self.subtotal())
```

- `Promotion`은 타입 별칭이다. `Callable[["Order"], int]`는 "`Order` 하나를 받아 `int`를 돌려주는 부를 수 있는 것"이다. `Order`는 아래에서 정의되므로 이름을 문자열로 썼다.
- `due`의 절차(상품 금액에서 할인을 빼고, 할인이 상품 금액을 넘지 않게 한다)는 바꾸지 않는다. 바뀌는 것은 할인액을 정하는 방법뿐이다.

테스트에는 함수 이름이 없는 할인도 나온다.

```python
def test_any_function_can_be_a_promotion():
    assert Order(LEE, BOOKS, lambda order: 2_000).due() == 65_000
```

### 따라 하기

1. 처음 상태를 보고, 지금의 방식으로 "가장 유리한 할인"을 구해 본다.

   ```sh
   python -m pytest -q test_promotions.py
   python -c "from orders import *; items = [LineItem('볼펜', 1000, 10), LineItem('공책', 2000, 2)]; kim = Customer('김하늘', 'gold'); print([cls(kim, items).due() for cls in [GoldMemberOrder, BulkItemOrder, LargeOrder]])"
   ```

   테스트는 `11 failed, 1 passed`이고, 둘째 명령은 `[13300, 13000, 14000]`을 출력한다. 가장 유리한 할인을 고르려고 같은 주문을 클래스마다 한 번씩, 세 번 만들었다.

2. `Order.__init__`에 `promotion: Promotion | None = None` 매개변수를 더해 저장하고, `discount`가 할인 함수가 있으면 그것을 불러 할인액을 돌려주게 바꾼다. `9 failed, 3 passed`가 된다.

3. 할인 함수 세 개를 채운다. 하위 클래스의 `discount` 본문을 옮기되, `self` 대신 인자로 받은 `order`를 쓴다. `5 failed, 7 passed`가 된다.

4. `best_promo`를 채운다. `PROMOTIONS`의 함수를 모두 불러 가장 큰 할인액을 돌려준다. `12 passed`가 된다.

5. 하위 클래스 세 개(`GoldMemberOrder`, `BulkItemOrder`, `LargeOrder`)를 지우고, `Order`와 `discount`의 docstring을 새 설계에 맞게 고친다. 테스트, `ruff check .`, `mypy .`를 다시 실행한다.

6. 커밋한다.

   ```sh
   git add orders.py
   git commit -m "14주차: 할인을 하위 클래스에서 전략 함수로"
   ```

### 확인

- 1번의 세 줄짜리 비교를 새 설계에서는 어떻게 쓰는가? 할인이 네 개로 늘면 두 방식에서 각각 무엇을 고쳐야 하는가?
- `test_best_promo_sees_new_promotions`는 `monkeypatch.setattr`로 `PROMOTIONS`를 바꾼다. `best_promo`가 목록을 함수 안에서 `PROMOTIONS`라는 이름으로 찾지 않고, 기본 인자(`def best_promo(order, promotions=PROMOTIONS)`)로 받았다면 이 테스트는 어떻게 되는가?
- 템플릿 메서드 방식이 더 나은 경우는 언제인가? 14.2의 비교표를 참고하라.

---

## 실습 2. 주문 상태 (25분)

### 이론 연결

- 14.3: 상태마다 클래스를 두고, 각 상태는 허용하는 동작만 재정의한다. 허용하지 않는 동작은 기본 클래스(`OrderState`)가 거절한다.
- 14.3: 상태 전이 표. 테스트가 표를 들고 20칸을 모두 확인한다.
- RF 10장: 조건부 로직을 다형성으로 바꾸기.

### 예제 설명

`lifecycle.py` 위쪽의 `OrderLifecycle`은 동작마다 상태를 묻는 if 문을 쓴다. 아래쪽에는 상태 클래스 다섯 개의 뼈대가 있고, 기본 클래스 `OrderState`는 모든 동작을 거절하도록 채워져 있다. 상태 클래스에 허용되는 동작을 채운 뒤 `OrderLifecycle`이 상태 객체에 일을 맡기게 바꾼다.

### 코드 설명

```python
TRANSITIONS = {
    ("pending", "pay"): "paid",
    ("pending", "cancel"): "cancelled",
    ("paid", "ship"): "shipped",
    ("paid", "cancel"): "cancelled",
    ("shipped", "deliver"): "delivered",
}


@pytest.mark.parametrize("action", ACTIONS)
@pytest.mark.parametrize("state", STATES)
def test_transition_table(state, action):
    order = lifecycle_in(state)
    expected = TRANSITIONS.get((state, action))
    if expected is None:
        with pytest.raises(InvalidTransition):
            getattr(order, action)()
        assert order.status == state  # 거절하면 상태는 그대로다
    else:
        getattr(order, action)()
        assert order.status == expected
```

- 상태 5개 × 동작 4개 = 20칸을 모두 시험한다. 표에 있는 5칸은 결과 상태를, 나머지 15칸은 거절을 확인한다. 4주차의 경계값처럼 "허용되지 않는 것"도 빠짐없이 시험하는 것이 요점이다.
- `lifecycle_in(state)`는 `PATHS`에 적힌 동작들을 차례로 해서 원하는 상태의 주문을 만든다.
- `getattr(order, "pay")()`는 `order.pay()`와 같다. 동작 이름을 문자열로 받아 부른다.

### 따라 하기

1. 처음 상태를 본다.

   ```sh
   python -m pytest -q test_lifecycle.py
   ```

   `2 failed, 20 passed`다. 실패는 `test_transition_table[pending-ship]`(`DID NOT RAISE`)과 `test_lifecycle_keeps_a_state_object`(`AttributeError`)다. 첫째 실패의 원인이 되는 줄을 `ship` 메서드에서 찾는다.

2. 상태 클래스를 채운다. `Pending`은 `pay`(→ `Paid()`)와 `cancel`(→ `Cancelled()`), `Paid`는 `ship`(→ `Shipped()`)과 `cancel`(환불 표시 `order.refunded = True` 후 → `Cancelled()`), `Shipped`는 `deliver`(→ `Delivered()`)를 재정의한다. `Delivered`와 `Cancelled`는 아무것도 재정의하지 않는다. `mypy lifecycle.py`가 통과하는지 확인한다. `OrderLifecycle`이 아직 상태 객체를 쓰지 않으므로 테스트 결과는 그대로다.

3. `OrderLifecycle`을 고친다.

   - `__init__`에서 `self.state: OrderState = Pending()`을 둔다. `self.refunded = False`는 그대로 둔다.
   - `status`는 `@property`로 바꾸어 `self.state.name`을 돌려준다.
   - 네 동작은 모두 한 줄이다. `self.state = self.state.pay(self)`처럼 지금 상태에 맡기고 돌려받은 다음 상태로 바꾼다.

   `22 passed`가 된다. 고친 `OrderLifecycle`에는 if 문이 하나도 없다.

4. 커밋한다.

   ```sh
   git commit -am "14주차: 주문 진행 상태를 상태 패턴으로"
   ```

### 확인

- 시작 코드의 "급한 주문은 먼저 보낸다" 줄은 어디로 갔는가? 이 요구가 정말 필요하다면 새 설계에서는 어떻게 표현하겠는가? (힌트: 그런 주문은 어느 상태에 있는가?)
- 결제 완료 상태에서 취소하면 환불한다. 이 지식은 시작 코드에서는 어디에 있었고, 지금은 어디에 있는가?
- 상태 객체에는 데이터가 없다. `Paid()`를 매번 새로 만드는 대신 하나만 만들어 두고 함께 써도 되는가? 12.5의 기준으로 답하라.

---

## 실습 3. 재입고 알림 (20분)

### 이론 연결

- 14.4: 주제(`Product`)는 구독자 목록만 알고, 일어난 일(`Restocked`)을 구독자에게 알린다. 누가 구독할지는 조립하는 곳이 정한다.
- 14.4 설계 선택: 소식은 불변 객체로 밀어준다. 구독자 하나가 실패해도 나머지에게는 알린다.
- 6주차: 실패는 `logger.exception`으로 기록한다.

### 예제 설명

반응하는 쪽(`AlertList`, `SearchIndex`, `RestockStats`)과 소식(`Restocked`)은 모두 채워져 있고 고치지 않는다. 지금의 `Product`는 이 세 객체를 생성자로 받아 직접 부른다. `Product`가 구독자 목록만 갖도록 고치고, `main`에서 세 객체의 메서드를 구독시킨다.

### 코드 설명

```python
class AlertList:
    def on_restocked(self, event: Restocked) -> None:
        if not event.was_out_of_stock:
            return
        for email in self.waiting.pop(event.sku, []):
            self.sent.append((email, f"{event.name} 재입고되었습니다"))
```

- 품절이었던 상품이 들어왔을 때만, 신청한 사람에게 한 번 알리고 목록에서 지운다.
- 구독자는 `alerts.on_restocked`처럼 객체의 메서드를 그대로 넘긴다. `alerts.on_restocked`는 `alerts`를 기억하는 부를 수 있는 값(바운드 메서드)이다. 테스트에서는 `received.append`나 `lambda`도 구독자가 된다.

```python
def test_failing_listener_does_not_stop_the_others(caplog):
    received = []

    def broken(event):
        raise RuntimeError("검색 서버 응답 없음")

    product = Product("B-001", "실용주의 프로그래머")
    product.subscribe(broken)
    product.subscribe(received.append)
    product.restock(5)
    assert product.stock == 5
    assert len(received) == 1
    assert "검색 서버 응답 없음" in caplog.text
```

첫째 구독자가 실패해도 재고는 바뀌고, 둘째 구독자는 소식을 받고, 실패는 기록에 남아야 한다.

### 따라 하기

1. 처음 상태를 본다.

   ```sh
   python -m pytest -q test_restock.py
   python restock.py
   ```

   테스트는 `5 failed`다. `restock.py`의 출력(알림 기록, 검색 재고, 통계)을 적어 둔다.

2. `Product`를 고친다.

   - 생성자는 `sku`, `name`만 받는다. 재고는 0에서 시작하고, 구독자 목록 `self._listeners: list[Listener] = []`을 둔다.
   - `subscribe(listener)`는 목록에 더하고, `unsubscribe(listener)`는 목록에서 뺀다.
   - `restock`은 수량을 검사하고 재고를 바꾼 뒤 `Restocked` 소식을 만들어, 목록의 구독자를 차례로 부른다. 우선 예외 처리 없이 쓴다.

   `1 failed, 4 passed`다. 실패한 테스트의 메시지를 보고, 구독자의 예외가 `restock` 밖으로 나왔을 때 재고는 어떻게 되었는지 적는다.

3. 구독자를 부르는 줄을 `try`/`except Exception`으로 감싸고, 실패하면 `logger.exception("재입고 구독자 실패: %r", listener)`로 기록한다. 목록은 `list(self._listeners)`로 복사본을 돈다. `5 passed`가 된다.

4. `main`을 고친다. 세 객체를 만든 뒤 `product.subscribe(alerts.on_restocked)`처럼 셋을 구독시킨다. `python restock.py`의 출력이 1번과 같은지 확인한다.

5. 커밋한다.

   ```sh
   git commit -am "14주차: 재입고 알림을 옵서버 패턴으로"
   ```

### 확인

- 고친 `Product`는 `AlertList`, `SearchIndex`, `RestockStats`를 아는가? "재입고되면 앱 푸시 알림도 보낸다"는 요구가 오면 어느 파일의 어디를 고치는가?
- 2번에서 구독자의 예외가 밖으로 나왔을 때, 재고는 바뀌었는데 일부 구독자만 소식을 받은 상태가 된다. 3번의 방식은 이 문제를 어떻게 다루는가? 남는 문제는 무엇인가?
- 알리는 도중에 구독자가 자기 자신을 구독 해지하면, 복사본을 돌지 않을 때 무슨 일이 생길 수 있는가?

---

## 실습 4. 되돌릴 수 있는 관리자 작업 (20분)

### 이론 연결

- 14.5: 작업 하나를 객체(커맨드)로 만든다. 커맨드는 실행할 때 되돌리는 데 필요한 값을 스스로 기억한다.
- 14.5: 호출자(`History`)는 무슨 작업인지 모른 채 실행하고, 기록하고, 마지막 것부터 되돌린다.
- 14.5 "되돌리기를 제대로 하려면"의 다섯 규칙.

### 예제 설명

`catalog.py`의 `ChangePrice`(가격 변경)와 `MacroCommand`(묶음 작업)는 채워져 있다. `AdjustStock`(재고 조정), `StopSale`(판매 중지), `History`를 채운다. 마지막에 위쪽의 예전 함수 세 개를 지운다.

### 코드 설명

```python
class MacroCommand:
    def execute(self) -> None:
        done: list[Command] = []
        try:
            for command in self.commands:
                command.execute()
                done.append(command)
        except Exception:
            for command in reversed(done):
                command.undo()
            raise
```

- 묶음의 커맨드를 차례로 실행하다가 하나가 실패하면, 이미 실행한 것들을 **역순으로** 되돌리고 예외를 다시 던진다. 묶음이 반만 된 상태로 남지 않는다.
- 맨 마지막의 `raise`는 잡은 예외를 그대로 다시 던진다. 실패를 삼키지 않는다(3주차).
- `MacroCommand`도 `execute`, `undo`, `describe`를 가지므로 커맨드다. 묶음 안에 묶음을 넣을 수 있다(13.4의 컴포지트와 같은 모양).

```python
def test_stop_sale_undo_restores_previous_value(catalog):
    history = History()
    history.run(StopSale(catalog, "B-001"))
    history.run(StopSale(catalog, "B-001"))  # 이미 멈춘 것을 또 멈춘다
    history.undo()
    assert item_state(catalog) == (30_000, 5, False)  # 두 번째를 되돌려도 여전히 멈춤
    history.undo()
    assert item_state(catalog) == (30_000, 5, True)
```

되돌리기는 "반대 동작"(판매 재개)이 아니라 "실행 전의 값으로"다.

### 따라 하기

1. `python -m pytest -q test_commands.py`를 실행한다. `9 failed`다.

2. `History`를 채운다. `run`은 실행하고 성공하면 목록에 더한다. `undo`는 목록이 비었으면 `IndexError`를 던지고, 아니면 마지막 커맨드를 꺼내 되돌리고 그 설명을 돌려준다. `log`는 설명 목록을 돌려준다. `6 failed, 3 passed`가 된다(가격 변경만 쓰는 테스트가 통과한다).

3. `AdjustStock`을 채운다. `execute`는 결과가 음수가 되면 `ValueError`를 던지고, 아니면 재고에 `delta`를 더한다. **검사를 먼저 하고 바꾼다.** `undo`는 `delta`를 뺀다. `2 failed, 7 passed`가 된다.

   순서를 바꾸어(먼저 더하고 나중에 검사) 실행해 보면 `test_failed_command_changes_nothing_and_is_not_recorded`가 `assert (30000, -1, True) == (30000, 5, True)`로 실패한다. 확인했으면 되돌린다.

4. `StopSale`을 채운다. `execute`에서 지금의 판매 여부를 기억해 두고 `False`로 바꾼다. `undo`는 기억한 값으로 되돌린다. 실행하지 않고 되돌리려 하면 `ChangePrice`처럼 `RuntimeError`를 던진다. `9 passed`가 된다.

5. 위쪽의 예전 함수 세 개(`change_price`, `adjust_stock`, `stop_sale`)와 그 구역 주석을 지운다. 폴더 전체를 확인한다.

   ```sh
   python -m pytest -q
   ruff check .
   mypy .
   ```

   `48 passed`가 나와야 한다.

6. 커밋한다.

   ```sh
   git commit -am "14주차: 관리자 작업을 커맨드로, 되돌리기와 작업 기록"
   ```

### 확인

- `ChangePrice`가 예전 가격을 생성자에서 기억한다면(`__init__`에서 `catalog.get(sku).price`를 읽어 둔다면) 어떤 순서로 작업할 때 되돌리기가 틀리는가? 예를 들어 보라.
- `History.run`이 `execute`보다 먼저 목록에 더한다면 어떤 테스트가 실패하는가? 왜 그런가?
- 14.5의 확인 질문(다시 하기)을 실제로 구현해 보려면 테스트를 어떻게 쓰겠는가? 테스트 두 개를 적어 보라.

---

## 팀 점검 (20분)

[팀 프로젝트 안내](../../PROJECT.md)의 14주차 점검 항목을 준비해 보여 준다.

- 행위 패턴 적용: 프로젝트에서 바뀌는 규칙(전략 후보), 상태를 묻는 if 문(상태 후보), "무엇이 일어나면 여러 곳이 반응하는" 곳(옵서버 후보), 되돌리기나 기록이 필요한 작업(커맨드 후보)을 찾아, 적용한 것 하나 이상을 적용 전후 코드와 함께 보여 준다. 적용하지 않기로 한 것은 근거를 적는다.
- 프로파일링 보고서 초안: 7주차, 9주차의 방법으로 큰 입력을 만들어 측정한 결과와 판단.

15주차에 발표한다. 발표 시간과 순서를 이번 주에 확인한다.

---

## 정리와 제출 (10분)

다음을 제출한다.

- 고친 네 파일과 `python -m pytest -q`(48개 통과), `ruff check .`, `mypy .` 결과
- 실습 1: 1번의 비교 결과와, 새 설계에서 같은 일을 하는 코드
- 실습 2: 시작 코드의 결함 줄과 그 이유
- 실습 3: 2번의 실패 메시지와 재고 상태
- 실습 4: 3번의 순서 실험 결과
- 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 전략 | 20% | 할인이 함수이고 `Order`가 받아 쓰며, `best_promo`가 전략이고, 하위 클래스를 지웠다 |
| 상태 | 25% | 상태마다 허용 동작만 재정의하고, `OrderLifecycle`에 if 문이 없으며, 20칸을 모두 통과한다 |
| 옵서버 | 20% | `Product`가 구독자 목록만 알고, 실패한 구독자가 나머지를 막지 않으며 기록된다 |
| 커맨드 | 25% | 실행 때 예전 값을 기억하고, 실패한 실행은 아무것도 바꾸지 않으며 기록되지 않고, 되돌리기가 역순이다 |
| 확인 질문 | 10% | |

### 더 해 보기

- 실습 2에 반품을 더한다. 배송 완료에서 `return_item`으로 반품(returned) 상태가 되고 환불한다. 테스트의 표에 칸을 먼저 더하고, 상태 클래스와 동작을 더한다. 시작 코드의 if 문 방식이었다면 몇 곳을 고쳐야 했을지 비교한다.
- 실습 4의 `History`에 다시 하기(redo)를 더한다. 되돌린 뒤 새 작업을 실행하면 다시 하기 목록을 비운다.
- 실습 1의 `PROMOTIONS`를 12주차처럼 등록 데코레이터로 채운다.

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week14/solution/`](../../labs/week14/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
