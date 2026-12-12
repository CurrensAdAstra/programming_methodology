---
title: 2주차 Session 2 (실습) - 도서관 연체 보고서 고쳐 쓰기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 2주차 Session 2 (실습, 2시간): 도서관 연체 보고서 고쳐 쓰기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md)

## 실습 개요

`library_report.py`는 출력은 맞지만 읽기 어렵다. 이 실습에서는 **출력을 한 글자도 바꾸지 않고** 코드를 고쳐 쓴다. 이름 → 함수 → 타입 힌트 → 모듈 순서로, 작은 단위에서 큰 단위로 올라간다. 단계마다 출력 비교 테스트를 돌리고, 통과하면 커밋한다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 시간 |
|---|---|---|---|
| 준비 | 파일 확인, 기준 상태 기록 | | 10분 |
| 실습 1 | 이름과 상수 | 2.1 | 20분 |
| 실습 2 | 함수 나누기 | 2.2 | 25분 |
| 실습 3 | 타입 힌트로 숨은 결함 찾기 | 2.4 | 20분 |
| 실습 4 | 모듈로 나누고 docstring 쓰기 | 2.3, 2.5 | 30분 |
| 정리 | 제출 | | 15분 |

## 준비 (10분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week02/starter/
├── library_report.py     고쳐 쓸 프로그램 (94줄)
├── loans.csv             대출 기록 10건
├── members.csv           회원 6명
├── expected_report.txt   올바른 출력 (테스트가 비교하는 기준)
└── test_report.py        출력 비교 테스트
```

```sh
cd labs/week02/starter
python library_report.py loans.csv members.csv 2026-03-31
python -m pytest -q
ruff check --extend-select PLW0602,PLW0603,PLR2004 library_report.py
mypy library_report.py
```

- 프로그램 출력은 `expected_report.txt`와 같다.
- 테스트는 `1 passed`다.
- ruff는 4건(전역 변수 3, 마법의 수 1)을 찾는다. `--extend-select`는 수업용 기본 규칙에 더해 전역 변수(PLW0602, PLW0603)와 마법의 수(PLR2004) 규칙을 켠다.
- mypy는 2건(전역 변수의 타입을 알 수 없음)을 찾는다.

네 결과를 일지에 적는다. 실습이 끝날 때 다시 돌려 비교한다.

### 출력 비교 테스트

```python
def run_report(loans_path, members_path, today):
    result = subprocess.run(
        [sys.executable, "library_report.py", str(loans_path), str(members_path), today],
        cwd=HERE, capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"}, check=True,
    )
    return result.stdout


def test_report_output_is_unchanged():
    expected = (HERE / "expected_report.txt").read_text(encoding="utf-8")
    assert run_report("loans.csv", "members.csv", "2026-03-31") == expected
```

- `subprocess.run`은 프로그램을 별도 프로세스로 실행하고 화면 출력을 문자열로 받는다. 명령행에서 직접 실행한 것과 같다.
- 결과를 `expected_report.txt`와 통째로 비교한다. 공백 하나만 달라도 실패한다.
- 이 테스트는 프로그램 **안**을 보지 않는다. 그래서 함수를 나누든 파일을 나누든, 겉으로 보이는 동작이 같으면 통과한다. 고쳐 쓰는 동안 이 테스트가 안전망이다. 4주차에 테스트를 자세히 다룬다.

**규칙**: 코드를 고칠 때마다 `python -m pytest -q`를 실행한다. 실패하면 바로 앞 변경을 되돌린다.

---

## 실습 1. 이름과 상수 (20분)

### 이론 연결

- 2.1: 이름은 "무엇"을 말한다. 숫자로만 구별하는 이름(`d1`, `d2`, `f1`, `f2`)과 아무것도 말하지 않는 이름(`data`, `t`, `x`)을 피한다.
- 2.1: 마법의 수에 이름을 붙인다. 이름은 편집기의 이름 바꾸기(F2)로 바꾼다.

### 예제 설명

`library_report.py`의 이름 대부분은 한두 글자다. 이 실습에서는 **이름과 상수만** 고친다. 함수를 나누거나 구조를 바꾸는 것은 실습 2에서 한다. 한 번에 한 가지만 바꿔야 테스트가 실패했을 때 원인을 바로 안다.

### 코드 설명

고칠 이름은 다음과 같다. 새 이름은 각자 정한다. 이론의 표를 참고한다.

| 지금 이름 | 들어 있는 것 | 어디서 |
|---|---|---|
| `data` | 대출 기록 행 목록 | 전역 |
| `mem` | 회원 번호 → [이름, 종류] | 전역 |
| `f1`, `f2` | 대출 CSV 경로, 회원 CSV 경로 | `load` |
| `f`, `r` | 열린 파일, CSV 한 행 | `load`, `calc`, `main` |
| `d1`, `d2` | 대출일, 연체 계산의 끝 날짜 | `calc` |
| `d`, `x` | 연체 일수, 연체료 | `calc` |
| `t` | 회원 번호 → 연체료 합계 | `main` |
| `a`, `b` | 한 건의 연체료, 한 건의 연체 일수 | `main` |
| `n`, `tot`, `late`, `k`, `i` | 연체 건수, 연체료 총합, 연체 목록, 회원 번호, 순위 | `main` |

마법의 수는 네 개다. 14(학생 대출 기간), 30(교직원 대출 기간), 100(하루 연체료, 원), 5000(최대 연체료, 원).

`mem[r[0]][1]`처럼 목록의 **위치**로 뜻을 나타내는 코드는 이름만으로 고칠 수 없다. 실습 4에서 다룬다.

### 따라 하기

1. VS Code에서 `library_report.py`를 연다. `data`에 커서를 두고 F2를 눌러 새 이름을 입력한다. 이 이름이 쓰인 모든 곳이 함께 바뀌는지 확인한다.

2. 표의 나머지 이름도 같은 방법으로 바꾼다. 몇 개 바꿀 때마다 테스트를 실행한다.

   ```sh
   python -m pytest -q
   ```

3. 파일 맨 위(가져오기 아래)에 상수 네 개를 정의하고, 코드의 숫자를 상수로 바꾼다. 단위가 있는 상수에는 주석으로 단위를 적는다.

4. 테스트가 통과하면 커밋한다.

   ```sh
   git add library_report.py
   git commit -m "2주차: 이름과 상수 정리"
   ```

### 확인

- F2로 바꾼 것과 "찾아 바꾸기"로 `d`를 바꾼 것은 결과가 어떻게 다른가? `d`를 찾아 바꾸기 하면 어떤 줄이 함께 망가지는가?
- `calc`는 이름을 바꾸지 않았다. 이 함수에 지금 붙일 수 있는 정확한 이름은 무엇인가? 그 이름이 어색하다면 무엇을 말해 주는가?
- 이름을 다 바꾼 뒤에도 읽기 어려운 줄을 하나 골라 적는다. 왜 이름만으로는 해결되지 않는가?

---

## 실습 2. 함수 나누기 (25분)

### 이론 연결

- 2.2: 플래그 인자는 "이 함수는 두 가지 일을 한다"는 신호다(논리적 응집). 둘로 나눈다.
- 2.2: 전역 변수는 숨은 입력이다. 필요한 값은 매개변수로 받고, 결과는 반환값으로 돌려준다.
- 2.2: 값을 돌려주는 함수는 출력하지 않는다. 출력은 `main` 한 곳에서 한다.

### 예제 설명

지금 구조에는 세 가지 문제가 있다. `load`는 결과를 돌려주지 않고 전역 변수를 채운다. `calc`는 플래그에 따라 연체 일수나 연체료 중 하나를 돌려준다. `main`은 계산과 출력을 한꺼번에 한다. 아래 목표 구조대로 나눈다. **동작은 바꾸지 않는다.** 연체 일수에 "일"을 붙이는 코드처럼 이상해 보이는 부분도 그대로 옮긴다.

### 코드 설명

목표 구조는 다음 함수 아홉 개다. 이름은 2.2의 규칙(값을 돌려주는 함수는 그 값을, 일을 하는 함수는 동사+목적어)을 따랐다.

| 함수 | 받는 것 | 돌려주는 것 | 하는 일 |
|---|---|---|---|
| `load_members(path)` | 회원 CSV 경로 | 회원 번호 → [이름, 종류] | 회원 CSV를 읽는다 |
| `load_loans(path)` | 대출 CSV 경로 | 대출 행 목록 | 대출 CSV를 읽는다 |
| `loan_period(member_type)` | 회원 종류 | 정수(일) | 대출 기간 |
| `overdue_days(loan, members, today)` | 대출 한 건 | 정수(일) | 연체 일수, 늦지 않았으면 0 |
| `fine_for(loan, members, overdue)` | 대출 한 건, 연체 일수 | 정수(원) | 연체료 |
| `fines_by_member(loans, members, today)` | 전체 대출 | 회원 번호 → 연체료 합계 | 회원별 연체료 |
| `overdue_list(loans, members, today)` | 전체 대출 | (이름, 제목, 연체 일수) 목록 | 연체된 대출만 고른다 |
| `longest_overdue(items, count)` | 위 목록, 개수 | 목록 | 연체 일수가 긴 순서로 count개 |
| `format_report(loans, members, today)` | 전체 대출, 회원, 기준일 | 문자열 | 보고서 전체 |

`main`은 세 줄이 된다. 명령행 인자 읽기, 자료 읽기, `print(format_report(...))`.

`format_report`는 출력할 줄을 목록에 모은 뒤 마지막에 한 문자열로 합친다.

```python
lines = [f"도서관 연체 보고서 ({today.isoformat()} 기준)", "=" * 30]
lines.append(f"대출 {len(loans)}건 중 연체 {len(items)}건")
lines.append("")              # print()가 출력하던 빈 줄
...
return "\n".join(lines)
```

- `print()` 한 번이 목록의 원소 하나가 된다. 빈 줄은 빈 문자열이다.
- `"\n".join(lines)`는 원소 사이에 줄바꿈을 넣어 하나로 합친다. `main`의 `print`가 마지막 줄바꿈을 붙이므로 출력이 원래와 같아진다.
- `f"..."`는 문자열 안에 `{식}`으로 값을 넣는 f-문자열이다. `{total:,}`는 천 단위 쉼표를 넣는다. 시작 코드의 `format(total, ",")`와 같다.

### 따라 하기

1. `load`를 `load_members`, `load_loans` 두 함수로 나누고 각각 결과를 돌려주게 한다. `global` 문과 전역 변수를 없앤다. 테스트를 실행한다.

2. `calc(r, flag)`를 `overdue_days`와 `fine_for`로 나눈다. 기준일(`TODAY`)은 매개변수 `today`로 받는다. 대출 기간 계산은 `loan_period`로 뽑는다. 테스트를 실행한다.

3. `main`에서 계산 부분을 `fines_by_member`, `overdue_list`, `longest_overdue`로 뽑는다. 테스트를 실행한다.

4. 출력 부분을 `format_report`로 옮겨 문자열을 돌려주게 하고, `main`은 그 문자열을 출력만 하게 한다. 테스트를 실행한다.

5. 기준 상태 검사를 다시 돌린다.

   ```sh
   ruff check --extend-select PLW0602,PLW0603,PLR2004 library_report.py
   mypy library_report.py
   ```

6. 커밋한다.

   ```sh
   git commit -am "2주차: 함수 나누기, 전역 변수와 플래그 인자 없애기"
   ```

### 확인

- `calc(r, True)`와 `overdue_days(loan, members, today)` 중 호출하는 줄만 보고 무엇이 돌아오는지 알 수 있는 것은 어느 쪽인가?
- 5번에서 ruff와 mypy의 결과는 준비 단계와 어떻게 달라졌는가? mypy가 "문제 없음"이라고 한 것은 코드에 문제가 없다는 뜻인가? (2.4의 "점진적 타이핑")
- `overdue_days`를 다른 프로그램(예: 반납 안내 문자 발송)에서 쓰려고 한다. 실습 2 전에는 무엇을 미리 해 둬야 했고, 지금은 무엇만 넘기면 되는가?

---

## 실습 3. 타입 힌트로 숨은 결함 찾기 (20분)

### 이론 연결

- 2.4: 타입 힌트는 함수의 약속이다. 힌트를 달아야 mypy가 함수 안을 검사한다.
- 2.4: mypy는 실행하지 않고, 주어진 자료로는 드러나지 않는 결함을 찾는다.

### 예제 설명

실습 2까지 마친 코드의 모든 함수에 타입 힌트를 단다. 지금 대출 한 건은 문자열 목록, 회원 정보는 회원 번호를 키로 하는 사전이다. 연체 목록의 원소는 (이름, 제목, 연체 일수) 세 값의 묶음인데, 명세상 연체 일수는 **정수**다. 이 약속을 적으면 mypy가 무엇을 말하는지 본다.

### 코드 설명

쓸 타입은 다음과 같다.

| 값 | 타입 힌트 |
|---|---|
| 파일 경로 | `str` |
| 대출 한 건 | `list[str]` |
| 대출 목록 | `list[list[str]]` |
| 회원 사전 | `dict[str, list[str]]` |
| 기준일 | `date` |
| 회원별 연체료 | `dict[str, int]` |
| 연체 목록 | `list[tuple[str, str, int]]` |
| 돌려주는 값이 없는 함수 | `-> None` |

빈 컬렉션으로 시작하는 지역 변수는 mypy가 원소 타입을 알 수 없으므로 변수에도 힌트를 단다.

```python
members: dict[str, list[str]] = {}
```

### 따라 하기

1. 힌트 없이 먼저 돌려 본다. 결과를 적는다.

   ```sh
   mypy library_report.py
   ```

2. 아홉 함수와 `main`의 매개변수, 반환값에 위 표대로 힌트를 단다. 빈 사전과 빈 목록으로 시작하는 변수에도 단다.

3. 다시 돌린다.

   ```sh
   mypy library_report.py
   ```

   `overdue_list` 근처에서 오류가 하나 나온다. 오류 메시지의 "got"과 "expected"가 각각 무엇인지 적는다.

4. **고치기 전에** 이 결함이 실제로 문제를 일으키는지 확인한다. `test_report.py` 맨 아래에 다음 테스트를 붙여 넣고 실행한다.

   ```python
   def test_longest_overdue_is_ordered_by_days(tmp_path):
       """연체 일수가 9일과 12일인 두 대출이 있으면 12일짜리가 먼저 나와야 한다."""
       loans = tmp_path / "loans.csv"
       members = tmp_path / "members.csv"
       loans.write_text(
           "member,title,borrowed,returned\n"
           "M01,짧게 늦은 책,2026-03-01,2026-03-24\n"
           "M01,길게 늦은 책,2026-03-01,2026-03-27\n",
           encoding="utf-8",
       )
       members.write_text("id,name,type\nM01,가나다,student\n", encoding="utf-8")
       output = run_report(loans, members, "2026-03-31")
       assert output.index("길게 늦은 책") < output.index("짧게 늦은 책")
   ```

   `tmp_path`는 pytest가 테스트마다 만들어 주는 빈 임시 폴더다. 여기에 작은 CSV 두 개를 만들어 프로그램에 넘긴다. `1 failed, 1 passed`가 나와야 한다.

5. 연체 목록에는 일수를 정수로 담고, "일"은 `format_report`에서 출력할 때 붙이도록 고친다. mypy와 테스트를 다시 돌린다.

   ```sh
   mypy library_report.py
   python -m pytest -q
   ```

   `Success`와 `2 passed`가 나오면 커밋한다.

   ```sh
   git commit -am "2주차: 타입 힌트 추가, 연체 일수를 문자열로 정렬하던 결함 수정"
   ```

### 확인

- 1번에서 mypy는 무엇이라고 했는가? 그 결과를 믿고 넘어갔다면 무엇을 놓쳤겠는가?
- `"9일"`과 `"12일"`을 문자열로 큰 순서로 정렬하면 어느 것이 먼저인가? 이유는?
- 주어진 자료(`loans.csv`)로 돌린 출력 비교 테스트는 왜 이 결함을 잡지 못했는가?
- 이 결함은 "계산과 출력 형식을 섞은 것"에서 생겼다. 2.2의 어느 원칙과 관련 있는가?

---

## 실습 4. 모듈로 나누고 docstring 쓰기 (30분)

### 이론 연결

- 2.5: 바뀔 가능성이 큰 곳(대출·연체료 규칙)을 한 모듈에 모은다. 의존은 한 방향으로만 흐른다.
- 2.4: 대출 한 건을 `list[str]` 대신 dataclass로 나타내면 각 값의 뜻과 타입이 코드에 드러난다.
- 2.3: docstring에는 서명만으로 알 수 없는 약속(경계에서의 동작, 단위)을 적는다.

### 예제 설명

한 파일에 있는 함수들을 맡은 일에 따라 네 파일로 나눈다. 이때 위치로 뜻을 나타내던 `loan[2]`, `members[id][1]`을 이름 있는 필드(`loan.borrowed_on`, `member.kind`)로 바꾼다. 실습 1에서 이름만으로 고칠 수 없었던 줄이 여기서 풀린다.

### 코드 설명

목표 구조는 이론 2.5의 그림과 같다.

| 파일 | 맡는 일 | 들어갈 것 |
|---|---|---|
| `records.py` | CSV를 읽어 객체로 만든다 | `Member`, `Loan` 클래스, `load_members`, `load_loans` |
| `rules.py` | 대출 기간과 연체료 규칙 | 상수 네 개, `overdue_days`, `fine_for` |
| `report.py` | 보고서 값 계산, 문자열 만들기 | `fines_by_member`, `overdue_list`, `longest_overdue`, `format_report` |
| `library_report.py` | 실행 진입점 | `main`과 `if __name__ == "__main__":` |

`records.py`의 두 클래스는 다음과 같다.

```python
@dataclass(frozen=True)
class Member:
    """도서관 회원."""

    member_id: str
    name: str
    kind: str  # "student" 또는 "staff"


@dataclass(frozen=True)
class Loan:
    """대출 한 건. 아직 반납하지 않았으면 returned_on이 None이다."""

    member_id: str
    title: str
    borrowed_on: date
    returned_on: date | None
```

- `@dataclass`는 필드 목록만 적으면 생성자(`__init__`)와 출력용 표현(`__repr__`)을 만들어 준다. `frozen=True`는 만든 뒤 값을 바꿀 수 없게 한다.
- 대출일과 반납일은 문자열이 아니라 `date`다. 문자열을 날짜로 바꾸는 일은 CSV를 읽을 때 한 번만 한다. 반납일이 빈 칸이면 `None`으로 둔다.

CSV를 읽을 때는 `csv.DictReader`를 쓰면 편하다.

```python
with open(path, encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        row["member"], row["title"], ...
```

- 첫 줄(머리글)을 열 이름으로 쓰고, 나머지 줄을 `{열 이름: 값}` 사전으로 내준다. "첫 줄이면 건너뛴다" 같은 코드가 필요 없고, `row[2]` 대신 `row["borrowed"]`로 읽는다.

의존 방향을 지키려면 가져오기(import)가 위에서 아래로만 향해야 한다.

```python
# report.py
from records import Loan, Member
from rules import fine_for, overdue_days
```

### 따라 하기

1. `records.py`를 만들고 두 클래스와 두 읽기 함수를 옮긴다. 읽기 함수는 `Member`, `Loan` 객체를 돌려주도록 고친다.

2. `rules.py`를 만들고 상수와 `overdue_days`, `fine_for`를 옮긴다. `loan[2]` 같은 위치 접근을 `loan.borrowed_on` 같은 필드 접근으로 바꾼다. 매개변수 타입도 `Loan`, `Member`로 바꾼다.

3. `report.py`를 만들고 나머지 계산 함수와 `format_report`를 옮긴다.

4. `library_report.py`에는 `main`만 남긴다. 필요한 함수를 가져온다.

5. 각 파일 맨 위에 그 파일이 맡은 일을 적은 모듈 docstring을, 각 함수에 한 줄 docstring을 쓴다. 서명만으로 알 수 없는 약속(예: "늦지 않았으면 0", "미반납이면 기준일까지 센다")을 넣는다.

6. 전체를 검사한다.

   ```sh
   python -m pytest -q
   mypy library_report.py records.py rules.py report.py
   ruff check --extend-select PLW0602,PLW0603,PLR2004 .
   ```

   `2 passed`, mypy `Success`, ruff `All checks passed`가 나오면 커밋한다.

   ```sh
   git add .
   git commit -m "2주차: 네 모듈로 나누고 docstring 추가"
   ```

### 확인

- `rules.py`를 열지 않고 `library_report.py`만 읽어도 이 프로그램이 무엇을 하는지 알 수 있는가?
- 이론 2.5의 확인 질문(학기 중 대출 기간 21일)을 이 구조에 적용하면 어느 파일을 고치는가?
- `rules.py` 맨 위에 `from report import format_report`를 한 줄 넣고 프로그램을 실행하면 어떤 일이 생기는가? 오류 메시지를 적고 되돌린다.
- 준비 단계에서 적은 ruff, mypy 결과와 지금을 비교한다. 줄 수는 늘었는가 줄었는가? 그래도 읽기 쉬워졌다면 1주차의 어느 기준으로 그것을 보여 줄 수 있는가?

---

## 정리와 제출 (15분)

1. 마지막 상태를 확인한다.

   ```sh
   python -m pytest -q
   git log --oneline -5
   ```

2. 다음을 제출한다.
   - 네 파일(`library_report.py`, `records.py`, `rules.py`, `report.py`)과 `test_report.py`
   - 준비 단계와 실습 4 마지막의 ruff, mypy 결과
   - 실습 1의 이름 대응표(옛 이름 → 새 이름)
   - 실습 3의 mypy 오류 메시지와 결함 설명
   - `git log --oneline` 출력(커밋 네 개)
   - 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 동작 보존 | 20% | 출력 비교 테스트가 단계마다 통과했고 커밋이 단계별로 나뉘어 있다 |
| 이름과 함수 | 25% | 한두 글자 이름과 마법의 수가 없고, 플래그 인자·전역 변수가 없으며, 출력은 `main`에서만 한다 |
| 타입 힌트와 결함 | 25% | 모든 함수에 힌트가 있고 mypy가 통과하며, 결함을 테스트로 확인한 뒤 고쳤다 |
| 모듈과 docstring | 20% | 네 파일의 역할이 표와 같고 의존이 한 방향이며, docstring에 서명에 없는 약속이 있다 |
| 확인 질문 | 10% | |

### 더 해 보기

- `rules.py`에 대한 단위 테스트를 써 본다. 파일 없이 `Loan`과 `Member` 객체를 직접 만들어 `overdue_days`와 `fine_for`를 호출한다. 출력 비교 테스트와 비교해 무엇이 편한가? 4주차의 예고편이다.
- 회원 CSV에 없는 회원 번호가 대출 CSV에 있으면 프로그램은 어떻게 되는가? 어디서 어떻게 알리는 것이 좋은가? 3주차의 주제다.

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week02/solution/`](../../labs/week02/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
