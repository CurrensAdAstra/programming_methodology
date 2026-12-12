---
title: 5주차 Session 2 (실습) - 영수증 계산기 디버깅
version: 0.3.0
updated: 2026-12-11
status: 검토용 초안
---

# 5주차 Session 2 (실습, 2시간): 영수증 계산기 디버깅

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md)

## 실습 개요

결함이 3개 들어 있는 `receipt.py`를 Session 1에서 배운 절차로 디버깅한다. 실습은 네 개이고, 각각 이론의 한 구간에 대응한다. 모든 실습은 같은 순서로 구성된다.

1. **이론 연결**: Session 1의 어느 내용을 적용하는가
2. **예제 설명**: 이 실습에서 다루는 상황은 무엇인가
3. **코드 설명**: 관련된 코드가 무슨 일을 하는가
4. **따라 하기**: 실제로 실행할 명령과 채울 표
5. **확인**: 다음 실습으로 넘어가기 전에 답할 질문

| 실습 | 내용 | 대응 이론 | 시간 |
|---|---|---|---|
| 준비 | 파일 확인, 도구 설치 | | 5분 |
| 실습 1 | 실패 재현과 기록 | 1.1, 1.2 | 20분 |
| 실습 2 | 가설과 실험으로 할인율 결함 찾기 | 1.3 | 25분 |
| 실습 3 | 트레이스백에서 값의 출처 추적하기 | 1.4 | 20분 |
| 실습 4 | 조건부 중단점으로 합계 결함 찾기 | 1.5 | 20분 |
| 정리 | 전체 확인, 제출 | | 10분 |

## 준비 (5분)

```
labs/week05/starter/
├── receipt.py        디버깅할 프로그램 (결함 3개)
├── orders.csv        입력 자료
└── test_receipt.py   테스트 10개 (수정 전 5개 실패)
```

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다. 필요한 도구(pytest 등)는 그때 모두 설치했다.

```sh
cd labs/week05/starter
python --version
```

`receipt.py`에는 결함 위치가 표시되어 있지 않다. 이 실습의 규칙은 하나다. **원인을 확인하기 전에는 코드를 고치지 않는다.**

### 프로그램 전체 구조

실습 전에 함수 여섯 개의 역할을 먼저 읽는다.

| 함수 | 입력 | 출력 | 하는 일 |
|---|---|---|---|
| `parse_line` | CSV 한 줄 | `Item` | 쉼표로 나눠 상품 하나를 만든다 |
| `load_items` | 줄 목록 | `Item` 목록 | 헤더를 건너뛰고 각 줄을 `parse_line`에 넘긴다 |
| `subtotal` | `Item` 목록 | 정수 | 단가 × 수량을 모두 더한다 |
| `category_totals` | `Item` 목록 | 분류 → 금액 사전 | 분류별로 금액을 모은다 |
| `discount_rate` | 합계 | 할인율(%) | 5만 원 이상 10, 10만 원 이상 20, 그 외 0 |
| `format_report` | `Item` 목록 | 문자열 | 위 함수들을 호출해 영수증을 만든다 |

호출 관계는 다음과 같다.

```
main
 ├ load_items ── parse_line        (자료를 읽는 쪽)
 └ format_report                   (자료를 쓰는 쪽)
     ├ category_totals
     ├ subtotal
     └ discount_rate
```

---

## 실습 1. 실패 재현과 기록 (20분)

### 이론 연결

- 1.1: 우리가 처음 보는 것은 장애다. 결함은 아직 보이지 않는다.
- 1.2: 재현 기록의 네 항목(명령, 입력, 기대 결과, 실제 결과)을 적는다. 가장 좋은 재현 기록은 실패하는 테스트다.

### 예제 설명

`orders.csv`의 상품 5개로 영수증을 출력하면 Session 1에서 본 올바른 출력이 나와야 한다. 실제로는 그렇지 않다. 이 실습에서는 **고치지 않고**, 무엇이 얼마나 잘못됐는지만 정확히 기록한다.

### 코드 설명

`test_receipt.py`의 테스트는 다섯 묶음이다. 각 테스트가 무엇을 재현하는지 읽는다.

```python
def test_category_totals_adds_items_in_same_category():
    items = [Item("사과", 3000, 4, "food"), Item("우유", 2500, 2, "food")]
    assert category_totals(items) == {"food": 17000}
```

- 입력은 같은 분류(`food`)의 상품 두 개다. 12,000원과 5,000원이므로 기대 결과는 17,000원이다.
- `category_totals`만 직접 호출한다. 파일 읽기나 출력이 끼어들지 않으므로, 실패하면 원인은 이 함수 안에 있다.

```python
@pytest.mark.parametrize(
    ("total", "expected"),
    [(0, 0), (49_999, 0), (50_000, 10), (99_999, 10), (100_000, 20), (150_000, 20)],
)
def test_discount_rate_boundaries(total, expected):
    assert discount_rate(total) == expected
```

- 4주차의 경계값 분석이다. 5만 원과 10만 원 경계의 바로 아래와 경계 값을 각각 검사한다.
- 여섯 사례가 따로 실행되므로 어느 구간에서 실패하는지 바로 보인다.

```python
def test_category_with_space_after_comma():
    items = load_items([HEADER, "키보드,45000,1, etc\n"])
    assert "기타: 45,000원" in format_report(items)
```

- 입력의 `, etc`에 쉼표 뒤 공백이 있다. `orders.csv`의 마지막 줄과 같은 형태다.
- 읽기(`load_items`)부터 출력(`format_report`)까지 전체를 거친다. 실패해도 어느 함수가 원인인지는 이 테스트만으로 알 수 없다.

### 따라 하기

1. 프로그램을 실행한다.

   ```sh
   python receipt.py orders.csv
   ```

   영수증 대신 `KeyError: ' etc'`로 끝나는 트레이스백이 나온다. 이것이 첫 번째 장애다.

2. 테스트를 실행한다.

   ```sh
   python -m pytest -q
   ```

   `5 failed, 5 passed`가 나온다. 실패한 테스트 이름과 메시지를 읽는다.

3. 실패 다섯 개를 장애 세 가지로 묶어 아래 표를 채운다. 첫 줄은 예시다.

   | 장애 | 재현 명령 | 입력 | 기대 결과 | 실제 결과 |
   |---|---|---|---|---|
   | A | `python -m pytest -q -k space_after_comma` | `키보드,45000,1, etc` | `기타: 45,000원` 포함 | `KeyError: ' etc'` |
   | B | | | | |
   | C | | | | |

### 확인

- `test_full_receipt`는 왜 장애 A와 같은 메시지로 실패하는가? 장애 B, C가 고쳐지지 않았는데도 이 테스트에서는 왜 보이지 않는가? (힌트: 1.1의 "감염이 출력에 도달해야 장애가 된다")
- 통과한 테스트 5개는 "그 부분에 결함이 없다"는 증거인가?

---

## 실습 2. 가설과 실험으로 할인율 결함 찾기 (25분)

### 이론 연결

- 1.3: 관찰 → 가설 → 예측 → 실험 → 결론. 예측은 결과를 보기 전에 적는다.
- 1.3: 경쟁 가설을 가르는 실험을 고른다. 한 번에 하나만 바꾼다.

### 예제 설명

합계 141,000원은 10만 원 이상이므로 20% 할인이 적용되어 112,800원이 되어야 한다. 테스트 결과를 보면 10만 원과 15만 원에서 할인율이 20이 아니라 10으로 나온다. 이 실습에서는 디버거 없이 **함수를 직접 호출하는 실험**만으로 결함을 찾는다.

### 코드 설명

할인과 관련된 코드는 두 곳이다.

```python
def discount_rate(total: int) -> int:
    """할인율(%). 5만 원 이상 10%, 10만 원 이상 20%."""
    if total >= 50_000:
        return 10
    if total >= 100_000:
        return 20
    return 0
```

- 합계를 받아 할인율을 정수(%)로 반환한다.
- `if`가 위에서 아래로 차례로 검사되고, 조건이 참이면 `return`으로 즉시 함수를 빠져나간다.

```python
    total = subtotal(items)
    rate = discount_rate(total)
    payment = total * (100 - rate) // 100
```

- `format_report` 안에서 할인율을 구한 뒤 결제 금액을 계산한다.
- `(100 - rate) // 100`이 아니라 `total * (100 - rate)`를 먼저 계산하고 100으로 나눈다. 정수 나눗셈 `//`의 위치가 결과에 영향을 준다.

코드를 읽고 결함이 보였더라도 고치지 말고 아래 절차로 **확인**한다. 눈으로 본 것은 가설이고, 실험 결과가 증거다.

### 따라 하기

1. 디버깅 일지를 만든다. 첫 관찰은 이미 있다.

   | # | 관찰 | 가설 | 예측 | 실험 | 결과 | 결론 |
   |---|---|---|---|---|---|---|
   | 1 | 15만 원의 할인율이 10 | | | | | |

2. 경쟁 가설 두 개를 적는다.
   - 가설 A: `discount_rate`는 올바른 값을 반환하는데 결제 금액 계산식이 틀렸다.
   - 가설 B: 결제 금액 계산식은 맞고 `discount_rate`가 잘못된 값을 반환한다.

3. 두 가설을 가르는 실험을 정하고, **실행 전에** 각 가설의 예측을 일지에 적는다.

   ```sh
   python -c "from receipt import discount_rate; print(discount_rate(141_000))"
   ```

4. 실행해 결과를 적고, 탈락한 가설에 줄을 긋는다.

5. 남은 가설을 더 좁힌다. "어느 구간부터 틀리는가"를 알아내는 실험을 한다.

   ```sh
   python -c "
   from receipt import discount_rate
   for total in (49_999, 50_000, 99_999, 100_000, 141_000):
       print(total, discount_rate(total))"
   ```

   출력을 일지에 옮기고, 올바른 구간과 틀린 구간의 경계가 어디인지 적는다.

6. 이제 가설을 코드 수준으로 적는다. 예: "합계가 ○○일 때 `discount_rate`의 ○번째 `if`가 먼저 참이 되어 ○○을 반환한다." 이 가설의 예측을 적은 뒤 코드를 다시 읽어 확인한다.

7. 원인이 확인되면 `discount_rate`만 수정하고 이 테스트만 다시 실행한다.

   ```sh
   python -m pytest -q -k discount_rate
   ```

   `6 passed`가 나오면 일지에 수정 내용과 결과를 적는다.

### 확인

- 3번 실험에서 가설 A가 맞았다면 결과는 무엇이었어야 하는가?
- `test_discount_rate_boundaries`의 여섯 사례 중 수정 전에 통과한 네 개는 이 결함을 왜 잡지 못했는가?
- 수정할 때 두 조건의 순서를 바꾸는 방법 말고 다른 방법이 있는가? 어느 쪽이 읽기 쉬운가?

---

## 실습 3. 트레이스백에서 값의 출처 추적하기 (20분)

### 이론 연결

- 1.4: 트레이스백은 아래에서 위로 읽는다. 예외가 난 줄은 감염이 드러난 곳이고, 결함은 그 값을 만든 곳에 있다.
- 1.5: 사후 디버깅으로 예외 시점의 변수를 보고, `up`으로 호출한 쪽 프레임에 올라간다.

### 예제 설명

`python receipt.py orders.csv`가 `KeyError: ' etc'`로 죽는다. 예외가 난 67행은 `label = CATEGORY_LABELS[category]`이고, 이 코드 자체에는 잘못이 없다. 문제는 `category`에 `' etc'`가 들어 있다는 것이다. 이 실습에서는 그 값이 **어디서 만들어졌는지** 거슬러 올라간다.

### 코드 설명

값이 지나가는 경로의 코드를 출력 쪽에서 입력 쪽으로 읽는다.

```python
    for category, amount in category_totals(items).items():
        label = CATEGORY_LABELS[category]          # 67행: 예외 발생
```

- `category`는 `category_totals`가 돌려준 사전의 키다.
- `CATEGORY_LABELS`에는 `"food"`, `"book"`, `"etc"` 세 키만 있다. 그 밖의 키는 `KeyError`가 된다.

```python
    for item in items:
        amount = item.unit_price * item.quantity
        totals[item.category] = amount
```

- 사전의 키는 `item.category`에서 온다. 이 함수는 값을 바꾸지 않고 그대로 키로 쓴다.

```python
def parse_line(line: str) -> Item:
    name, unit_price, quantity, category = line.rstrip("\n").split(",")
    return Item(name, int(unit_price), int(quantity), category)
```

- `item.category`는 여기서 만들어진다. 한 줄을 쉼표로 나눈 네 번째 조각이다.
- `rstrip("\n")`은 줄 끝의 줄바꿈만 지운다.
- 단가와 수량은 `int()`를 거치지만 이름과 분류는 나눈 그대로 들어간다.

### 따라 하기

1. 트레이스백의 맨 아랫줄을 글자 단위로 읽고, 키 값을 따옴표까지 그대로 일지에 적는다. `'etc'`와 무엇이 다른가?

2. 사후 디버깅으로 예외 시점을 연다.

   ```sh
   python -m pdb -c continue receipt.py orders.csv
   ```

   트레이스백이 출력된 뒤 `(Pdb)` 프롬프트가 나온다. 지금 위치는 예외가 난 `format_report`의 67행이다.

3. 이 프레임의 값을 확인한다.

   ```
   (Pdb) p category
   ' etc'
   ```

4. 호출한 쪽으로 한 단계 올라가 원본 자료를 본다.

   ```
   (Pdb) up
   > receipt.py(81)main()
   (Pdb) p items[-1]
   ```

   마지막 상품의 `category` 값을 일지에 적는다. 다른 상품의 분류와 비교한다(`p [item.category for item in items]`).

5. `q`로 나온다. 이제 감염은 `format_report`가 아니라 `items`가 만들어질 때 이미 생겼다는 것을 안다. 가설을 적는다. 예: "`parse_line`이 ○○을 ○○하지 않아서 분류에 공백이 남는다."

6. 가설을 가르는 실험을 한다. 예측을 먼저 적는다.

   ```sh
   python -c "from receipt import parse_line; print(repr(parse_line('키보드,45000,1, etc\n').category))"
   ```

7. 원인이 확인되면 `parse_line`만 수정하고 관련 테스트를 실행한다.

   ```sh
   python -m pytest -q -k space_after_comma
   ```

### 확인

- 67행을 `CATEGORY_LABELS[category.strip()]`으로 고쳐도 `test_category_with_space_after_comma`는 통과한다. 이 수정은 왜 나쁜가? `test_full_receipt`의 결과는 어떻게 되는가? (힌트: `category_totals`가 만드는 사전의 키)
- `" 45000"`처럼 단가 앞에 공백이 있을 때는 왜 예외가 나지 않았는가?
- 트레이스백에 `parse_line`이 나오지 않은 이유는 무엇인가?

---

## 실습 4. 조건부 중단점으로 합계 결함 찾기 (20분)

### 이론 연결

- 1.5: 반복문의 특정 회차에서만 상태가 잘못될 때 조건부 중단점을 쓴다.
- 1.1: 결함이 실행되어도 특정 입력에서만 감염이 생긴다.

### 예제 설명

`test_category_totals_adds_items_in_same_category`가 실패한다. 식품 합계가 17,000원이어야 하는데 5,000원이다. 5,000원은 두 번째 상품(우유)의 금액과 같다. 분류마다 상품이 하나뿐이면 이 문제는 나타나지 않는다. 이 실습에서는 디버거로 **값이 잘못되는 바로 그 순간**을 잡는다.

### 코드 설명

```python
def category_totals(items: list[Item]) -> dict[str, int]:
    """분류별 합계."""
    totals: dict[str, int] = {}
    for item in items:
        amount = item.unit_price * item.quantity      # 49행
        totals[item.category] = amount                # 50행
    return totals
```

- `totals`는 빈 사전으로 시작한다. 키는 분류, 값은 그 분류의 금액이다.
- 반복문은 상품마다 한 번씩 돈다. 49행에서 이 상품의 금액을 구하고, 50행에서 사전에 넣는다.
- 관심 있는 순간은 "이 상품의 분류가 **이미 사전에 있을 때**" 50행이 실행되는 순간이다. 이 조건을 Python 식으로 쓰면 `item.category in totals`다.

### 따라 하기

1. 가설과 예측을 일지에 적는다. 예: "같은 분류의 두 번째 상품을 처리할 때 50행이 기존 값을 ○○한다. 50행 실행 전 `totals['food']`는 12000이고, 실행 후에는 ○○이 될 것이다."

2. 디버거로 실행하고 조건부 중단점을 건다.

   ```sh
   python -m pdb receipt.py orders.csv
   ```

   ```
   (Pdb) b receipt.py:50, item.category in totals
   (Pdb) c
   ```

   프로그램이 50행에서 멈춘다. 첫 번째 상품(사과)에서는 멈추지 않았다는 점을 확인한다.

   앞 실습에서 코드를 고치며 줄 수가 달라졌다면 50 대신 `totals[item.category] = amount`가 있는 줄의 번호를 쓴다.

3. 50행을 실행하기 **전**의 상태를 본다.

   ```
   (Pdb) p item.name, item.category, amount
   (Pdb) p totals
   ```

4. 한 줄 실행하고 **후**의 상태를 본다.

   ```
   (Pdb) n
   (Pdb) p totals
   ```

   전후 값을 일지에 적고 예측과 비교한다.

5. `c`를 한 번 더 입력하면 조건이 참이 되는 다음 회차에서 멈춘다. 어느 상품인지 확인하고 `q`로 나온다.

6. `category_totals`만 수정하고 테스트를 실행한다.

   ```sh
   python -m pytest -q -k same_category
   ```

VS Code를 쓰는 경우: 50행에 중단점을 만들고 우클릭 → "조건 편집"에 `item.category in totals`를 입력한 뒤 F5로 실행한다. 변수 창에서 `totals`를 펼쳐 보고 F10으로 한 줄 실행한다.

### 확인

- 조건 없이 `b receipt.py:50`만 걸었다면 몇 번 멈췄겠는가? 상품이 5만 개라면?
- 5번에서 두 번째로 멈춘 상품은 무엇인가? 실습 3의 수정을 먼저 했는지에 따라 답이 달라지는 이유는?
- 이 결함은 실습 1의 `python receipt.py orders.csv` 실행에서는 왜 보이지 않았는가?

---

## 정리와 제출 (10분)

1. 전체 테스트를 실행한다.

   ```sh
   python -m pytest -q
   ```

   `10 passed`가 나와야 한다.

2. 프로그램을 실행해 Session 1의 올바른 출력과 한 줄씩 비교한다.

   ```sh
   python receipt.py orders.csv
   ```

3. 다음을 제출한다.
   - 수정한 `receipt.py`
   - 실습 1의 재현 기록 표
   - 디버깅 일지(결함 3개 각각에 대해 관찰, 가설, 예측, 실험, 결과, 결론)
   - 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 재현 기록 | 20% | 네 항목이 모두 있고 다른 사람이 그대로 실행할 수 있다 |
| 디버깅 일지 | 50% | 예측이 실험 전에 적혀 있고, 버린 가설도 남아 있다 |
| 수정 | 20% | 테스트 10개가 통과하고, 값이 만들어지는 곳을 고쳤다 |
| 확인 질문 | 10% | |

### 더 해 보기

- `orders.csv`가 헤더만 있을 때 프로그램은 어떻게 동작하는가? 그 동작은 올바른가? 테스트로 고정한다.
- 수량에 `abc`가 들어오면 어떤 트레이스백이 나오는가? 사용자가 이해할 수 있는 메시지로 바꾸려면 3주차의 무엇을 적용해야 하는가?

## 강사용 자료

예시 풀이와 결함별 설명은 [`labs/week05/solution/`](../../labs/week05/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
