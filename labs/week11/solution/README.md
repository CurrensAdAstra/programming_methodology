---
title: 11주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 11주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더는 실습 4까지 마친 상태다. 예전 코드의 테스트(`legacy_check.py`)는 실행할 때마다 `orders.json`을 만들므로 풀이 폴더에는 넣지 않았다.

```sh
cd labs/week11/solution
python -m pytest -q                       # 31 passed (몇 번을 실행해도 같다)
mypy pricing.py orders.py shop.py         # Success
python shop.py                            # 주문 두 건, shop_orders.json 생성
```

## 단계별 기대 결과

| 시점 | `test_pricing` | `test_coupons` | `test_order_service` |
|---|---|---|---|
| 준비 | 10 failed | 13 failed, 2 passed | 6 failed |
| 실습 2 뒤 | 10 passed | 3 failed, 12 passed | 6 failed |
| 실습 3 뒤 | 10 passed | 15 passed | 6 failed |
| 실습 4 뒤 | 10 passed | 15 passed | 6 passed |

준비 단계의 `test_coupons` 2개 통과는 정액 쿠폰이 이미 구현되어 있어 금액 5,000원, 30,000원에서 약속을 지키기 때문이다.

## 실습별 요점

**실습 1.** 첫 실행은 `1 passed`, 두 번째는 `AssertionError: assert 2 == 1`. 원인은 `orders.json`에 남은 첫 실행의 주문이다. 테스트를 반복 가능하게 하려면 파일 이름과 번호 매기는 방식을 알고 지워야 하는데, 이것이 의미 결합이다. 진단 표의 예:

| 하는 일 | 바뀌는 이유 | 요구하는 사람 | 숨은 의존 |
|---|---|---|---|
| 검증 | 최소 주문 금액 도입 | 영업 | 없음 |
| 금액 계산 | 쿠폰·배송비 변경 | 영업 | 없음 |
| 저장 | DB 이전, 파일 위치 | 운영 | `orders.json`, 현재 폴더, 시계 |
| 메일 | 문구, 문자 추가 | 고객지원 | 화면(`print`) |

**실습 2.** 결제 금액 63,000원. 편의점 수령은 새 설계에서 `pricing.py`를 고치지 않고 새 클래스로 넣는다. 무게 기반 배송비는 `fee(amount)` 약속으로는 표현할 수 없어 약속을 바꿔야 한다. 모든 변경에 닫을 수는 없고, 지금 설계는 "배송 방법의 종류가 늘어나는" 변경에 닫혀 있다.

**실습 3.** 실패는 `FixedAmountCoupon(amount_off=5000)`과 금액 0, 1,000, 4,999의 세 조합이다. 3,000원 주문의 결제 금액은 고치기 전 standard 500원, pickup -2,000원이고, 고친 뒤 2,500원, 0원이다. 쿠폰이 약속을 어긴 것이지 `order_total`의 잘못이 아니다. mypy는 타입(`int`)만 보므로 값의 범위 약속은 확인하지 못한다. `ValueError`를 던지는 방법은 "모든 금액에 대해 금액을 돌려준다"는 상위 약속에 없던 실패를 더하는 것(사전 조건 강화)이어서 역시 LSP 위반이다.

**실습 4.** 대응: `InMemoryOrderStore`는 가짜, `FixedClock`은 스텁, `FakeMailer`는 스파이, `Mock()`은 목. "저장 전에는 메일을 보내지 않는다"를 시험하려면 저장소와 발송기가 공유하는 기록(호출 순서를 남기는 스파이 한 쌍)이나, `Mock`의 `mock_calls`로 순서를 확인해야 한다. `shop.py`를 두 번 실행하면 번호가 3, 4로 이어진다. 실제 저장소는 원래 그래야 하며, 테스트가 가짜를 쓰는 이유가 바로 이 차이를 분리하기 위해서다.

## 진행 시 유의점

- 실습 1 뒤에 `orders.json`을 지우지 않은 학생이 있다. 폴더 전체 테스트에는 영향이 없지만 Git 상태가 지저분해진다. 강의 자료 폴더의 `.gitignore`에 `orders.json`, `shop_orders.json`을 넣어 두었다.
- 실습 4의 메일 본문 형식(`39,000원`)과 제목의 `1번`은 테스트가 확인하는 최소한이다. 문구는 자유롭게 써도 된다.
- 이번 주부터 팀 점검이 시작된다. 주제 제안서를 내지 않은 팀은 점검 시간에 바로 쓰게 한다.
