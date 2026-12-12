---
title: 14주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-12
---

# 14주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더는 실습 1~4를 모두 마친 상태다.

```sh
cd labs/week14/solution
python -m pytest -q      # 48 passed
ruff check .             # All checks passed!
mypy .                   # Success: no issues found in 8 source files
python restock.py
```

네 모듈은 `mypy --strict`도 통과한다. 예시 풀이의 `lifecycle.py`는 상태 클래스를 `OrderLifecycle`보다 위에 두었다. 학생이 시작 코드의 순서(`OrderLifecycle`이 위)를 그대로 두어도 동작과 검사 결과는 같다.

## 단계별 기대 결과

Python 3.12, pytest 8 환경에서 실제로 실행한 결과다.

| 시점 | `test_promotions` | `test_lifecycle` | `test_restock` | `test_commands` |
|---|---|---|---|---|
| 처음 | 1 passed, 11 failed | 20 passed, 2 failed | 5 failed | 9 failed |
| 실습 1의 2단계 후(`Order`가 할인 함수를 받음) | 3 passed, 9 failed | | | |
| 실습 1의 3단계 후(할인 함수 세 개) | 7 passed, 5 failed | | | |
| 실습 1의 4~5단계 후 | 12 passed | | | |
| 실습 2의 2단계 후(상태 클래스) | | 20 passed, 2 failed | | |
| 실습 2의 3단계 후(위임) | | 22 passed | | |
| 실습 3의 2단계 후(예외 처리 없음) | | | 4 passed, 1 failed | |
| 실습 3의 3단계 후 | | | 5 passed | |
| 실습 4의 2단계 후(`History`) | | | | 3 passed, 6 failed |
| 실습 4의 3단계 후(`AdjustStock`) | | | | 7 passed, 2 failed |
| 실습 4의 4단계 후(`StopSale`) | | | | 9 passed |

폴더 전체로는 처음 `27 failed, 21 passed`, 마지막 `48 passed`다.

실습 3에서 실패하는 구독자를 넣어 직접 실행하면 다음과 같이 기록되고 재고는 5가 된다.

```
ERROR restock: 재입고 구독자 실패: <function broken at 0x...>
RuntimeError: 검색 서버 응답 없음
재고 5
```

## 실습별 메모

### 실습 1

- 할인 함수를 `Order`의 메서드로 남겨 두려는 학생이 있다. 함수가 `self` 대신 `order`를 받는다는 점, 그래서 클래스 밖에 있어야 다른 주문에도 쓸 수 있다는 점을 짚는다.
- `best_promo`에서 `max([...])` 대신 `max(...)`에 제너레이터를 넘기는 것은 어느 쪽이든 괜찮다. 전략 목록이 비어 있으면 `max`가 `ValueError`를 낸다는 점은 확인 질문으로 써도 좋다(`default=0`).

확인 질문 답:

- 새 설계: `max(promo(order) for promo in PROMOTIONS)`, 곧 `Order(kim, items, best_promo).due()`. 할인이 네 개로 늘면 템플릿 메서드 방식은 하위 클래스를 더하고 비교하는 모든 코드를 고친다. 전략 방식은 함수를 더하고 `PROMOTIONS`에 넣는다(등록 데코레이터를 쓰면 그것도 없다).
- 기본 인자는 함수를 정의할 때 한 번 평가되므로, 나중에 모듈의 `PROMOTIONS`를 바꿔도 `best_promo`는 예전 목록을 쓴다. 테스트는 `62,000`이 아니라 `67,000`을 받아 실패한다.
- 절차가 여러 단계이고 그 단계들이 함께 바뀌며, 절차 자체를 바꾸지 못하게 해야 할 때. 할인처럼 한 가지 일이 독립적으로 바뀌는 경우에는 전략이 낫다.

### 실습 2

- 2단계에서 테스트 수가 바뀌지 않아 당황하는 학생이 있다. 상태 클래스를 아직 아무도 쓰지 않기 때문이라고 미리 알려 준다.
- `OrderLifecycle`의 `status`를 속성으로 남기고 동작마다 `self.status = self.state.name`을 함께 바꾸는 풀이도 통과한다. 같은 사실을 두 곳에 두면 어긋날 수 있다는 점을 짚고 `@property`를 권한다.

확인 질문 답:

- 사라졌다. 표에 없는 칸이므로 `Pending.ship`이 없고, 기본 동작이 거절한다. 정말 필요하면 "후불 주문"이라는 별도 상태를 두고 그 상태에서 `ship`을 허용하는 식으로, 규칙을 표에 드러나게 표현한다.
- 시작 코드에서는 `cancel` 메서드의 `elif` 한 갈래에, 지금은 `Paid.cancel`에 있다. 결제 완료 상태의 규칙이 한 클래스에 모인다.
- 된다. 상태 객체에 바뀌는 데이터가 없으므로 공유해도 테스트 간섭이 없다(12.5의 판단 기준).

### 실습 3

- 구독자를 부를 때 `listener(event)` 대신 `listener.on_restocked(event)`처럼 메서드 이름에 기대는 풀이는 `received.append`, `lambda` 구독자 테스트에서 실패한다. 구독자는 "부를 수 있는 것"이라는 약속(`Listener`)을 다시 짚는다.
- `except Exception: pass`로 실패를 삼키면 `caplog` 검사에서 실패한다. 3주차의 "조용한 실패"와 연결한다.

확인 질문 답:

- 모른다. `main`(조립 지점)에 구독 한 줄을 더하고, 푸시 알림 객체를 만든다. `Product`는 고치지 않는다.
- 재고는 바뀌었고, 실패한 구독자 앞의 구독자만 소식을 받은 상태가 된다. 3번 방식은 나머지 구독자에게도 소식을 보내고 실패를 기록한다. 실패한 구독자는 그 소식을 놓친 채로 남으므로, 다시 보내기(재시도 대기열) 같은 별도 장치가 필요할 수 있다.
- 리스트를 돌면서 원소를 지우면 다음 원소를 건너뛴다. 어떤 구독자는 소식을 받지 못한다.

### 실습 4

- 3단계의 순서 실험에서 `test_macro_rolls_back_when_a_step_fails`도 함께 실패한다. 묶음 안의 재고 조정이 바꾼 값이 되돌려지지 않기 때문이다.
- `StopSale.undo`를 `on_sale = True`로 쓰면 `test_stop_sale_undo_restores_previous_value`가 첫 번째 `undo` 뒤 검사에서 실패한다.

확인 질문 답:

- 가격 변경 커맨드 둘(27,000원, 25,000원)을 먼저 만들어 둔 뒤 차례로 실행하면, 둘 다 만들 때의 30,000원을 기억한다. 두 번째를 되돌리면 27,000원이 아니라 30,000원으로 돌아간다.
- `test_failed_command_changes_nothing_and_is_not_recorded`. 실패한 작업이 기록에 남고, 나중에 그것을 되돌리면 하지도 않은 작업을 되돌리게 된다.
- 예: "되돌린 뒤 다시 하면 되돌리기 전 값이 된다", "되돌린 뒤 새 작업을 하면 다시 하기를 할 수 없다(`IndexError`)".

## 시간이 모자랄 때

네 실습은 서로 독립적이다. 시간이 모자라면 실습 3을 과제로 돌린다. 실습 2의 3단계까지는 반드시 수업 중에 마치게 한다. 15주차의 "조건부 로직을 다형성으로 바꾸기" 리팩터링이 이 결과를 다시 쓴다.
