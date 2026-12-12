---
title: 5주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-11
status: 검토용 초안
---

# 5주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더의 `receipt.py`는 결함 3개를 고친 버전이고, 고친 곳마다 `[수정]` 주석이 있다.

```sh
cd labs/week05/solution
python -m pytest -q        # 10 passed
python receipt.py orders.csv
```

## 결함 세 가지

| 실습 | 장애 | 감염 | 결함 | 수정 |
|---|---|---|---|---|
| 2 | 10만 원 이상인데 할인 10% | `rate == 10` | `discount_rate`에서 `>= 50_000` 검사가 먼저라 20% 구간에 도달하지 못함 | 큰 기준(`>= 100_000`)을 먼저 검사 |
| 3 | `KeyError: ' etc'` | `item.category == ' etc'` | `parse_line`이 필드의 공백을 제거하지 않음 | 각 필드에 `strip()` 적용 |
| 4 | 식품 합계 5,000원 | `totals['food'] == 5000` | `category_totals`가 `=`로 덮어씀 | `totals.get(분류, 0) + amount`로 누적 |

## 실습별 기대 결과

**실습 1.** 수정 전 `5 failed, 5 passed`. 실패 다섯 개는 장애 세 가지로 묶인다.

- A: `test_category_with_space_after_comma`, `test_full_receipt` (둘 다 `KeyError`)
- B: `test_discount_rate_boundaries`의 100000, 150000 사례
- C: `test_category_totals_adds_items_in_same_category`

`test_full_receipt`가 A로만 실패하는 이유는 예외로 중단되어 B, C의 감염이 출력에 도달하기 전에 끝나기 때문이다.

**실습 2.** `discount_rate(141_000)`은 10을 반환하므로 가설 A(계산식 오류)가 탈락한다. 구간 실험 결과는 49,999 → 0, 50,000 → 10, 99,999 → 10, 100,000 → 10, 141,000 → 10이다. 10만 원 미만은 모두 올바르므로 경계 사례 여섯 개 중 네 개는 이 결함을 잡지 못한다.

**실습 3.** 사후 디버깅에서 `p category`는 `' etc'`, `up` 뒤 `p items[-1]`은 `Item(name='키보드', unit_price=45000, quantity=1, category=' etc')`다. 67행에 `category.strip()`을 넣는 수정은 `test_category_with_space_after_comma`만 통과시키고, 사전에 `'etc'`와 `' etc'` 두 키가 남아 `test_full_receipt`에서 "기타"가 두 줄로 나온다. 값이 만들어지는 곳을 고쳐야 한다는 점을 이 사례로 설명한다. 단가 앞 공백이 문제 되지 않는 이유는 `int()`가 앞뒤 공백을 허용하기 때문이다.

**실습 4.** 조건부 중단점은 우유에서 처음 멈춘다. 실행 전 `totals`는 `{'food': 12000}`, `n` 실행 후 `{'food': 5000}`이다. 실습 3을 먼저 고쳤다면 `c`로 키보드에서 한 번 더 멈추고, 고치지 않았다면 `' etc'`가 새 키라서 멈추지 않고 `KeyError`로 끝난다.

## 진행 시 유의점

- 실습 2에서 코드를 읽자마자 결함을 알아채는 학생이 많다. 그래도 일지에 예측을 먼저 적게 한다. 이 실습의 목표는 결함을 찾는 것이 아니라 절차를 익히는 것이다.
- 실습 3 → 4 순서를 지켜야 실습 4의 두 번째 정지가 나타난다.
- 앞 실습에서 줄 수가 달라지면 실습 4의 줄 번호 50이 달라진다. `l` 명령이나 편집기로 확인하게 한다.
