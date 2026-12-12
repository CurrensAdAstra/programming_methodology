---
title: 3주차 Session 2 (실습) - 수강 신청 처리기의 오류 처리 고치기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 3주차 Session 2 (실습, 2시간): 수강 신청 처리기의 오류 처리 고치기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md)

## 실습 개요

`enroll.py`는 정상 신청은 올바르게 처리하지만, 오류를 알리고 처리하는 방식이 잘못되어 있다. 실패를 성공으로 세고, 깨진 과목 목록을 조용히 넘기고, `-O`로 실행하면 학번 검사가 사라진다. 테스트 7개 중 6개가 실패한 상태에서 시작해, 실습 하나를 끝낼 때마다 정해진 테스트가 통과하게 만든다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 통과하게 되는 테스트 | 시간 |
|---|---|---|---|---|
| 준비 | 증상 확인 | | (1개 통과) | 10분 |
| 실습 1 | 결과 코드를 예외로 | 3.1 | 성공 건수, 거절 이유 | 20분 |
| 실습 2 | 삼킨 예외를 드러내기 | 3.2 | 과목 목록 오류의 행 번호 | 25분 |
| 실습 3 | 경계에서 검증하고 assert 자리 찾기 | 3.3, 3.4 | `-O`에서도 학번 거절 | 20분 |
| 실습 4 | with와 맨 위 오류 처리 | 3.5 | 트레이스백 없는 오류 메시지 2개 | 25분 |
| 정리 | 제출 | | (7개 통과) | 20분 |

## 준비 (10분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week03/starter/
├── enroll.py            고칠 프로그램
├── courses.csv          과목 5개 (정상)
├── courses_broken.csv   4행의 학점이 "3학점"으로 깨진 과목 목록
├── requests.csv         신청 13건 (그중 7건은 거절되어야 함)
└── test_enroll.py       테스트 7개
```

다음 네 가지를 실행하고 결과를 일지에 적는다.

```sh
cd labs/week03/starter
python enroll.py courses.csv requests.csv
python -O enroll.py courses.csv requests.csv
python enroll.py courses_broken.csv requests.csv
python -m pytest -q
```

- 첫 번째: `성공 10건, 거절 3건`. 실제로는 6건 성공, 7건 거절이어야 한다.
- 두 번째(`-O`): 7자리 학번 `2026004`가 수강 신청되어 학점 목록에 나온다.
- 세 번째: 오류 없이 끝나고, MA201을 신청한 6행과 14행이 "없는 과목"으로 거절된다.
- 테스트: `6 failed, 1 passed`.

자동 검사 도구로도 본다. `BLE001`은 `Exception`을 통째로 잡는 코드, `SIM115`는 `with` 없이 연 파일, `S101`은 `assert`를 찾는다.

```sh
ruff check --extend-select BLE001,SIM115,S101 enroll.py
```

6건이 나온다.

### 테스트의 구조

```python
def run(*args, optimize=False):
    command = [sys.executable] + (["-O"] if optimize else []) + ["enroll.py", *args]
    result = subprocess.run(command, cwd=HERE, capture_output=True, text=True, ...)
    return result.returncode, result.stdout, result.stderr
```

- 2주차처럼 프로그램을 별도 프로세스로 실행한다. 이번에는 화면 출력(`stdout`)뿐 아니라 **오류 출력**(`stderr`)과 **종료 코드**(`returncode`)도 돌려받는다. 오류를 사용자에게 어떻게 알리는지가 이번 주의 주제이기 때문이다.
- `optimize=True`이면 `python -O`로 실행한다.

각 테스트의 docstring 맨 앞 `[실습 N]`은 그 테스트가 어느 실습에서 통과하게 되는지 알려 준다. 처음부터 통과하는 `test_valid_requests_are_enrolled`는 정상 신청의 결과가 바뀌지 않았는지 지키는 안전망이다.

---

## 실습 1. 결과 코드를 예외로 (20분)

### 이론 연결

- 3.1: 반환값은 확인을 빠뜨려도 아무 일이 없다. 예외는 무시하면 프로그램이 멈춘다.
- 3.2: 예외는 호출한 쪽이 어떻게 처리하는가로 묶는다. 신청 한 건의 거절 사유는 모두 `EnrollmentError`의 하위 예외로 만든다.

### 예제 설명

`enroll`은 결과 코드 다섯 가지(0, -1, -2, -3, -4)를 돌려주는데 `main`은 -1만 확인한다. 그래서 정원 초과, 학점 초과, 중복 신청이 "성공"으로 세어지고 거절 목록에도 나오지 않는다. 결과 코드를 예외로 바꾸어, 호출하는 쪽이 확인을 빠뜨릴 수 없게 하고 거절 이유를 메시지에 담는다.

### 코드 설명

지금 코드의 핵심 두 부분이다.

```python
def enroll(courses, credits, student, code) -> int:
    """신청 한 건을 처리하고 결과 코드를 돌려준다."""
    if code not in courses:
        return UNKNOWN_COURSE
    course = courses[code]
    if student in course.students:
        return DUPLICATE
    if len(course.students) >= course.capacity:
        return COURSE_FULL
    if credits.get(student, 0) + course.credits > MAX_CREDITS:
        return OVER_CREDIT_LIMIT
    course.students.append(student)
    credits[student] = credits.get(student, 0) + course.credits
    return OK
```

```python
        result = enroll(courses, credits, student, code)
        if result == UNKNOWN_COURSE:
            rejected.append((line_no, "없는 과목"))
        else:
            succeeded += 1
```

- 검사 네 가지의 순서는 맞다. 과목이 있는지 → 이미 신청했는지 → 정원 → 학점.
- 문제는 호출하는 쪽이다. `else`가 "-1이 아닌 모든 것"을 성공으로 처리한다.
- 결과 코드는 "정원 초과"라는 사실만 전하고, 어느 과목의 정원이 몇 명이었는지는 전하지 못한다.

바꿀 모습은 다음과 같다.

```python
class EnrollmentError(Exception):
    """신청 한 건을 받아들일 수 없다. 그 건만 거절하고 다음 신청을 계속 처리한다."""


class CourseFullError(EnrollmentError):
    """정원이 찼다."""
```

- `class 이름(부모):`로 예외 클래스를 만든다. 본문에는 docstring만 있어도 된다. `Exception`의 기능(메시지 담기, 트레이스백)을 그대로 물려받는다.
- `raise CourseFullError(f"정원 초과: {code}, 정원 {course.capacity}명")`처럼 던질 때 메시지를 넘긴다. `str(error)`로 그 메시지를 꺼낸다.
- `except EnrollmentError as error:`는 `EnrollmentError`와 그 하위 예외를 모두 잡는다.

### 따라 하기

1. 결과 코드 상수 다섯 개를 지우고, 예외 클래스 다섯 개를 만든다. `EnrollmentError`와 그 하위 예외 `UnknownCourseError`, `DuplicateRequestError`, `CourseFullError`, `CreditLimitError`다. 각각 한 줄 docstring을 단다.

2. `enroll`이 결과 코드를 돌려주는 대신 알맞은 예외를 던지게 고친다. 반환 타입은 `-> None`이 된다. 메시지에는 무엇이 문제인지와 관련 값(과목 코드, 정원, 현재 학점)을 넣는다.

3. `main`에서 `enroll` 호출을 `try`로 감싸고, `EnrollmentError`를 잡으면 `(행 번호, str(error))`를 거절 목록에 넣고 다음 줄로 넘어간다. 예외가 없을 때만 성공 건수를 늘린다.

4. 실행하고 테스트한다.

   ```sh
   python enroll.py courses.csv requests.csv
   python -m pytest -q
   ```

   `처리 결과: 성공 6건, 거절 7건`이 나오고, 테스트는 `4 failed, 3 passed`가 된다.

5. 커밋한다.

   ```sh
   git add enroll.py
   git commit -m "3주차: 결과 코드를 예외로 바꿈"
   ```

### 확인

- 결과 코드 방식에서 "정원 초과 학생을 대기자 명단에 넣는다"는 요구가 생기면 어디를 고쳐야 하는가? 예외 방식에서는?
- `enroll`을 호출하는 다른 함수를 새로 만들면서 `try`를 빠뜨렸다면 무슨 일이 생기는가? 결과 코드 방식에서 확인을 빠뜨린 것과 비교하라.
- mypy는 결과 코드를 확인하지 않은 원래 코드에서 문제를 찾았는가? 왜 찾을 수 없는가?

---

## 실습 2. 삼킨 예외를 드러내기 (25분)

### 이론 연결

- 3.2: `except Exception: continue`는 무슨 문제든 없던 일로 만든다. 처리할 수 있는 예외만 잡는다.
- 3.2: 내부 사정(`ValueError`)을 호출하는 쪽에 의미 있는 예외(`CatalogError`)로 바꿔 던지고, `from`으로 원인을 연결한다. 메시지에 파일과 행을 담는다.
- 3.3: 과목 목록이 틀리면 모든 결정이 틀릴 수 있으므로 신청 처리를 시작하지 않는다.

### 예제 설명

`courses_broken.csv`의 4행은 학점이 `3학점`이다. 지금 프로그램은 이 줄을 조용히 건너뛰고, MA201을 신청한 학생 둘을 "없는 과목"으로 거절한다. 과목 목록에 문제가 있으면 신청을 처리하지 말고, 어느 파일 몇 행이 무엇 때문에 잘못됐는지 알리고 멈추게 한다.

### 코드 설명

```python
def load_courses(path: str) -> dict[str, Course]:
    courses = {}
    file = open(path, encoding="utf-8")
    for line in file.readlines()[1:]:
        try:
            code, name, credits, capacity = line.strip().split(",")
            courses[code] = Course(code, name, int(credits), int(capacity))
        except Exception:
            continue
    file.close()
    return courses
```

이 `try`에서 날 수 있는 예외는 두 가지다.

| 원인 | 예외 | 예 |
|---|---|---|
| 칸 수가 4개가 아니다 | `ValueError: not enough values to unpack` 또는 `too many values` | `MA201,선형대수,3` |
| 학점이나 정원이 정수가 아니다 | `ValueError: invalid literal for int()` | `3학점` |

`except Exception`은 이 둘뿐 아니라, 예를 들어 `Course`를 `Cours`로 잘못 쓴 오타(`NameError`)까지 삼킨다. 그러면 모든 과목이 사라지고 모든 신청이 "없는 과목"이 된다.

고칠 방향은 다음과 같다.

```python
for line_no, line in enumerate(lines[1:], 2):
    fields = line.strip().split(",")
    if len(fields) != 4:
        raise CatalogError(f"{path} {line_no}행: 칸이 4개여야 하는데 {len(fields)}개다")
    code, name, credits, capacity = fields
    try:
        courses[code] = Course(code, name, int(credits), int(capacity))
    except ValueError as error:
        raise CatalogError(f"{path} {line_no}행: 학점과 정원은 정수여야 한다: {line.strip()!r}") from error
```

- `enumerate(..., 2)`는 2부터 번호를 센다. 1행은 머리글이므로 첫 자료가 2행이다.
- 칸 수는 `try` 없이 `if`로 먼저 확인한다. 예상할 수 있는 문제는 예외를 기다리지 않고 직접 검사하는 편이 메시지를 정확히 쓰기 좋다.
- `except ValueError`만 잡는다. `int()`가 내는 예외다.
- `{line.strip()!r}`의 `!r`은 값을 따옴표와 함께 보여 준다. 앞뒤 공백이 있는지도 드러난다.
- `CatalogError`는 `EnrollmentError`의 하위 예외가 **아니다.** 처리 방법(멈춤)이 다르기 때문이다.

### 따라 하기

1. `CatalogError` 클래스를 만든다. docstring에 "신청을 처리할 수 없으므로 멈춘다"는 처리 정책을 적는다.

2. `load_courses`를 위 방향대로 고친다. 파일 이름과 행 번호를 메시지에 넣는다. 이번 실습에서는 `open`과 `close`는 그대로 둔다(실습 4에서 고친다).

3. 깨진 과목 목록으로 실행해 트레이스백을 읽는다.

   ```sh
   python enroll.py courses_broken.csv requests.csv
   ```

   트레이스백이 두 덩어리로 나오고, 그 사이에 `The above exception was the direct cause of the following exception:`이 있다. 위 덩어리와 아래 덩어리의 마지막 줄을 각각 일지에 적는다.

4. `from error`를 지우고 다시 실행해 무엇이 달라지는지 본다. 확인했으면 되돌린다.

5. 테스트한다. `3 failed, 4 passed`가 된다. 커밋한다.

   ```sh
   python -m pytest -q
   git commit -am "3주차: 과목 목록 오류를 삼키지 않고 행 번호와 함께 알림"
   ```

### 확인

- 3번 트레이스백의 두 덩어리는 각각 누구에게 필요한 정보인가?
- 4번에서 `from error`를 지웠을 때 두 덩어리 사이의 문장은 어떻게 바뀌었는가? 원인 예외가 기록되는 것은 같은가?
- 깨진 과목 한 줄만 건너뛰고 나머지 과목으로 신청을 처리하는 정책도 가능하다. 그 정책을 택한다면 무엇을 반드시 함께 해야 하는가?

---

## 실습 3. 경계에서 검증하고 assert 자리 찾기 (20분)

### 이론 연결

- 3.3: 바깥에서 들어오는 자료는 경계(`parse_request`)에서 검증한다. 안쪽(`enroll`)은 검증된 자료라고 믿는다.
- 3.4: 입력 검증은 `if`와 `raise`로 한다. `assert`는 `-O`에서 사라진다. `assert`는 "절대 일어나면 안 되는" 내부 불변식에 쓴다.

### 예제 설명

`parse_request`는 신청 줄의 칸 수와 학번 자릿수를 `assert`로 검사한다. 보통 실행에서는 `AssertionError`가 나고, 그것을 `main`의 `except Exception`이 받아 "형식 오류"라고만 적는다. `-O`로 실행하면 검사가 통째로 사라져 7자리 학번이 신청된다. 검증을 예외로 바꾸고, `assert`는 알맞은 자리로 옮긴다.

### 코드 설명

```python
def parse_request(line: str) -> tuple[str, str]:
    parts = line.strip().split(",")
    assert len(parts) == 2
    student, code = parts
    assert len(student) == 8 and student.isdigit()
    return student, code
```

- 두 `assert`가 검사하는 것은 **사용자가 만든 파일의 내용**이다. 일어날 수 있는 일이므로 예외로 알려야 한다(3.4의 표).
- 8은 마법의 수다(2주차). 학번 자릿수라는 이름을 붙인다.
- `student.isdigit()`은 문자열이 숫자로만 되어 있으면 참이다.

`main`의 처리 부분은 지금 `try`가 두 개다.

```python
        try:
            student, code = parse_request(line)
        except Exception:
            rejected.append((line_no, "형식 오류"))
            continue
        try:
            enroll(courses, credits, student, code)
        except EnrollmentError as error:
            ...
```

`parse_request`가 `EnrollmentError`의 하위 예외(`InvalidRequestError`)를 던지게 하면, 두 호출을 하나의 `try` 안에 넣고 `except EnrollmentError` 하나로 처리할 수 있다. 줄 형식이 틀린 것도 "그 건만 거절하고 계속한다"는 같은 처리 정책을 따르기 때문이다.

`enroll`에서 학점을 더한 뒤에는 다음 불변식이 성립해야 한다. "어떤 학생의 학점 합계도 `MAX_CREDITS`를 넘지 않는다." 바로 위에서 검사했으므로 절대 깨질 수 없다. 깨졌다면 `enroll`의 결함이다. 이것이 `assert`의 자리다.

### 따라 하기

1. `InvalidRequestError(EnrollmentError)`를 만들고, 학번 자릿수 상수를 정의한다.

2. `parse_request`의 두 `assert`를 `if`와 `raise InvalidRequestError(...)`로 바꾼다. 메시지에 무엇이 틀렸는지와 그 값을 넣는다(예: 학번 `'2026004'`).

3. `main`에서 두 `try`를 하나로 합치고 `except Exception`을 없앤다.

4. `enroll` 끝에 학점 불변식을 `assert`로 적고, 왜 불변식인지 주석을 단다.

5. 보통 모드와 `-O` 모드로 모두 실행해 8행이 거절되는지 확인한다.

   ```sh
   python enroll.py courses.csv requests.csv
   python -O enroll.py courses.csv requests.csv
   ```

6. 테스트한다. `2 failed, 5 passed`가 된다. 커밋한다.

   ```sh
   python -m pytest -q
   git commit -am "3주차: 신청 줄 검증을 예외로, assert는 내부 불변식에만"
   ```

### 확인

- 4번에서 넣은 `assert`를 `-O`로 실행하면 사라진다. 그래도 괜찮은 이유는 무엇인가?
- `enroll`은 학번 형식을 다시 검사하지 않는다. 누군가 `parse_request`를 거치지 않고 `enroll`을 직접 호출하면 어떻게 되는가? 이 위험을 줄이는 방법은?
- 12행(`20260003`, 칸이 하나)의 거절 메시지가 실습 전과 어떻게 달라졌는가?

---

## 실습 4. with와 맨 위 오류 처리 (25분)

### 이론 연결

- 3.5: 반드시 돌려줘야 하는 자원은 `with`로 연다. 예외로 빠져나가도 닫힌다.
- 3.5: 예상한 치명적 오류는 프로그램 맨 위에서 한 번 잡아 메시지와 종료 코드로 알린다. 예상하지 못한 오류(결함)는 잡지 않는다.

### 예제 설명

실습 2 이후 과목 목록이 깨지면 프로그램이 멈추기는 하지만, 사용자는 긴 트레이스백을 보게 된다. 신청 파일 이름을 잘못 쓰면 `FileNotFoundError` 트레이스백이 나온다. 그리고 `load_courses`는 예외가 나면 `file.close()`에 도달하지 못한다. 사용자에게는 한 줄짜리 메시지와 종료 코드 1을, 개발자에게는 예상 밖의 결함에 대한 트레이스백을 남기도록 정리한다.

### 코드 설명

```python
def main(argv: list[str]) -> int:
    """argv: [과목 목록 CSV, 신청 CSV]. 정상 종료면 0, 처리할 수 없으면 1을 돌려준다."""
    try:
        courses = load_courses(argv[0])
        with open(argv[1], encoding="utf-8") as file:
            lines = file.readlines()
    except (CatalogError, OSError) as error:
        print(f"오류: {error}", file=sys.stderr)
        return 1
    ...
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

- `main`이 `sys.argv`를 직접 읽지 않고 인자로 받는다. 2주차의 "숨은 입력을 인자로"와 같다.
- `except (CatalogError, OSError)`는 괄호 안의 예외 중 하나라도 나면 잡는다. 파일이 없을 때 나는 `FileNotFoundError`는 `OSError`의 하위 예외다.
- `print(..., file=sys.stderr)`는 표준 오류로 출력한다.
- `sys.exit(숫자)`는 그 숫자를 종료 코드로 프로그램을 끝낸다.
- 잡는 범위는 **파일을 읽는 부분**뿐이다. 신청 처리 중에 예상 밖의 예외가 나면 잡지 않고 트레이스백이 나오게 둔다.

### 따라 하기

1. `load_courses`의 `open`과 `close`를 `with` 문으로 바꾼다. 파일은 줄을 모두 읽은 뒤 바로 닫고, 처리는 `with` 블록 밖에서 한다.

2. `main`을 위 모양으로 고친다. 신청 파일도 `with`로 읽는다.

3. 오류 상황 두 가지를 실행해 출력과 종료 코드를 확인한다.

   ```sh
   python enroll.py courses_broken.csv requests.csv
   echo $?                         # Windows PowerShell: echo $LASTEXITCODE
   python enroll.py courses.csv no_such_file.csv
   echo $?
   ```

   두 경우 모두 `오류:`로 시작하는 한 줄과 종료 코드 1이 나와야 한다.

4. 테스트와 자동 검사를 실행한다.

   ```sh
   python -m pytest -q
   ruff check --extend-select BLE001,SIM115,S101 enroll.py
   mypy enroll.py
   ```

   테스트는 `7 passed`다. ruff는 1건(`S101`, 실습 3에서 넣은 불변식 `assert`)만 남는다.

5. 모듈 docstring에 이 프로그램의 오류 처리 정책을 적는다. 어떤 오류는 그 건만 거절하고 계속하며, 어떤 오류는 멈추는지 3.3의 표처럼 쓴다. 커밋한다.

   ```sh
   git commit -am "3주차: with로 파일 정리, 치명적 오류는 메시지와 종료 코드로 알림"
   ```

### 확인

- 4번에서 남은 `S101` 경고는 고쳐야 하는가? 도구가 이 `assert`의 의도를 구별하지 못하는 이유는?
- `main`의 `except`를 `except Exception`으로 넓히면 무엇을 잃는가? `load_courses` 안의 `Course(...)`를 `Cours(...)`로 일부러 잘못 쓰고, 두 경우의 출력을 비교해 본 뒤 되돌린다.
- 오류 메시지를 표준 출력으로 내보내면 `python enroll.py ... > result.txt`를 실행한 사용자는 어떤 일을 겪는가?

---

## 정리와 제출 (20분)

1. 처음과 지금을 비교한다.

   ```sh
   python enroll.py courses.csv requests.csv
   python -m pytest -q
   ruff check --extend-select BLE001,SIM115,S101 enroll.py
   git log --oneline -4
   ```

2. 다음을 제출한다.
   - 고친 `enroll.py`
   - 준비 단계와 마지막의 실행 결과, 테스트 결과, ruff 결과
   - 실습 2의 트레이스백 두 덩어리의 마지막 줄
   - 모듈 docstring에 쓴 오류 처리 정책
   - 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 예외 설계 | 25% | 결과 코드가 없고, 처리 방법에 따라 `EnrollmentError`와 `CatalogError`가 나뉘어 있다 |
| 예외 삼키기 제거 | 20% | `except Exception`이 없고, 잡는 예외가 좁으며, 바꿔 던질 때 `from`을 쓴다 |
| 검증과 assert | 20% | 입력 검증은 예외로, `assert`는 내부 불변식에만 있고 주석이 있다 |
| 자원과 메시지 | 20% | 파일은 `with`로 열고, 치명적 오류는 한 줄 메시지와 종료 코드 1로 알린다 |
| 정책 문서와 확인 질문 | 15% | 정책이 docstring에 있고 확인 질문에 답했다 |

### 더 해 보기

- 거절된 신청을 `rejected.csv` 파일(행 번호, 학번, 과목, 이유)로 저장하는 기능을 더한다. 파일 쓰기도 `with`로 한다. 저장 중에 오류가 나면 어떻게 할 것인가?
- 같은 학생의 신청이 한 과목이라도 거절되면 그 학생의 신청 전체를 취소하는 정책(전부 아니면 전무)으로 바꾼다면 무엇을 바꿔야 하는가?

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week03/solution/`](../../labs/week03/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
