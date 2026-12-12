---
title: 10주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 10주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더의 `parking.py`는 실습 4까지 마친 상태이고, 실습별로 만든 부분에 `[실습 N]` 주석이 있다. `legacy_parking.py`와 테스트 파일은 시작 폴더와 같다.

```sh
cd labs/week10/solution
python -m pytest -q        # 39 passed
mypy parking.py            # Success
```

## 단계별 기대 결과

| 시점 | `test_ticket` | `test_vehicle` | `test_same_as_legacy` | `test_discount_policy` |
|---|---|---|---|---|
| 준비 | 가져오기 오류 | 가져오기 오류 | 가져오기 오류 | 가져오기 오류 |
| 실습 1 뒤 | 7 passed | 가져오기 오류 | 가져오기 오류 | 가져오기 오류 |
| 실습 3 뒤 | 7 passed | 7 passed | 20 passed | 가져오기 오류 |
| 실습 4 뒤 | 7 passed | 7 passed | 20 passed | 5 passed |

## 실습별 요점

**실습 1.** 예전 코드의 25시간 요금은 2,500원이다(`.seconds`가 하루를 버려 60분으로 셈). 규칙대로면 `base_fee(1500)`은 최대 요금 20,000원이다. 불변식을 `parked_minutes` 안에서 확인하면 잘못된 주차권이 만들어진 뒤 한참 지나 요금을 계산할 때에야 드러난다. `frozen=True`를 빼면 `test_ticket_cannot_be_changed_after_creation`이 실패한다.

**실습 2.** 성질이 n개면 클래스 2ⁿ개(3개면 8, 4개면 16)가 필요하다. 전기차 할인율은 이미 `ElectricCar`와 `ElectricCompactCar` 두 곳에 있고, 장애인 할인을 넣은 계층에서는 전기차가 들어간 조합마다 적혀 네 곳이 된다. 개조된 차는 객체의 클래스를 바꿀 수 없으므로 새 객체를 만들어 갈아 끼워야 한다. 클래스마다 다른 것은 동작이 아니라 **할인율 값**이라는 점이 실습 3의 힌트다.

**실습 3.** 새 설계에서는 할인 종류가 몇 개든 클래스는 `FixedDiscount`, `Vehicle` 둘이고 상수만 늘어난다. 전기차 할인율 변경은 `ELECTRIC` 한 곳이다. 국가유공자 테스트는 `FixedDiscount("국가유공자", 100)`이라는 값만 새로 만들므로 `parking.py`를 고칠 필요가 없다. 비교 테스트에 하루를 넘긴 주차를 넣으면 실패하는데, 틀린 쪽은 예전 코드다. 비교 테스트는 "같다"를 보장할 뿐 "옳다"를 보장하지 않는다는 점을 짚는다.

**실습 4.** 주말 할인을 넣으려고 `parking_fee`를 한 번(`percent`를 `rate(ticket)`으로) 고쳤고, 그 뒤로는 새 할인 종류에 대해 고칠 필요가 없다. mypy 오류는 다음과 같다.

```
bad_discount.py:9: error: Incompatible types in assignment (expression has type "HolidayDiscount", variable has type "Discount")  [assignment]
```

ABC를 썼다면 `class FixedDiscount(Discount):`처럼 상속을 적고, `Discount`에 `@abstractmethod`를 붙여야 한다. 실습 3에서 처음부터 `rate(ticket)`을 만들었다면 쓰지 않는 인자를 받는 메서드가 생긴다. 요구가 생겼을 때 인터페이스를 바꾸는 편이 낫다는 것이 이 실습의 의도다(15주차의 "추측성 일반화").

## 진행 시 유의점

- 실습 3에서 `Vehicle`의 기본값을 `[]`로 쓴 학생은 dataclass가 `ValueError: mutable default <class 'list'> for field discounts is not allowed: use default_factory`를 낸다. 6주차의 가변 기본값과 연결해 설명하기 좋은 순간이다.
- 실습 4에서 `Discount` 프로토콜을 `Ticket`보다 위에 쓰면 이름 오류가 난다. 정의 순서를 안내한다.
- 팀 프로젝트 안내는 [`PROJECT.md`](../../../PROJECT.md)에 있다. 주제 제안서 마감(11주차 점검 전)을 수업 끝에 다시 알린다.
