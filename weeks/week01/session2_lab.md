---
title: 1주차 Session 2 (실습) - 환경 만들기와 두 코드 비교
version: 0.3.0
updated: 2026-12-11
status: 검토용 초안
---

# 1주차 Session 2 (실습, 2시간): 환경 만들기와 두 코드 비교

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md)

## 실습 개요

먼저 16주 동안 쓸 개발 환경을 만든다. 그다음 같은 일을 하는 두 코드 `grades_a.py`와 `grades_b.py`를 이론에서 세운 세 기준(가독성, 정확성, 변경 용이성)으로 하나씩 **재서** 비교한다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 시간 |
|---|---|---|---|
| 준비 | 파일 받기 | | 5분 |
| 실습 1 | 수업용 환경 만들기 | 1.5 | 25분 |
| 실습 2 | 가독성 재기: 읽는 시간과 문제 목록 | 1.2, 1.3, 1.4 | 20분 |
| 실습 3 | 정확성 재기: 경계 입력 | 1.2, 1.3 | 20분 |
| 실습 4 | 변경 용이성 재기: 요구사항 변경과 커밋 | 1.2, 1.5 | 30분 |
| 정리 | 제출 | | 20분 |

## 준비 (5분)

강사가 안내한 방법으로 강의 자료 폴더를 받는다(Git 저장소 주소로 `git clone`, 또는 압축 파일). 이 문서에서 **강의 자료 폴더**는 `requirements.txt`가 들어 있는 맨 위 폴더를 말한다.

```
강의 자료 폴더/
├── requirements.txt       수업용 도구 목록
├── weeks/                 주차별 이론·실습 문서
└── labs/week01/starter/
    ├── grades_a.py           성적 처리 A
    ├── grades_b.py           성적 처리 B (A와 같은 일)
    ├── test_grades.py        두 모듈에 똑같이 적용하는 테스트
    ├── check_inputs.py       경계 입력 비교 도구 (실습 3)
    └── test_change_request.py 요구사항 변경 테스트 (실습 4)
```

---

## 실습 1. 수업용 환경 만들기 (25분)

### 이론 연결

- 1.5: 좋은 습관은 도구가 지켜 준다. 가상 환경은 "내 컴퓨터에서는 되는데"를 줄이고, 도구 목록을 파일로 남겨 누구나 같은 환경을 다시 만들게 한다.
- 1.5: 작업 순서는 "수정 → 자동 검사 → 테스트 → 커밋"이다. 이 실습에서 그 네 단계에 필요한 도구를 모두 설치한다.

### 예제 설명

16주 동안 쓸 도구는 `requirements.txt`에 적혀 있다. 이 파일을 읽어 가상 환경 하나에 한 번에 설치한다. 이후 모든 실습은 이 환경을 켠 상태에서 한다. 환경을 만드는 데는 uv를 쓴다. uv는 Python 버전 설치, 가상 환경 생성, 패키지 설치를 한 도구로 처리한다.

### 코드 설명

`requirements.txt`는 한 줄에 패키지 하나씩, 필요한 최소 버전과 함께 적은 목록이다.

```
pytest>=8.0         테스트 실행 (1주~)
pytest-cov>=5.0     테스트 커버리지 (4주)
ruff>=0.6           스타일·실수 검사 (1~2주)
mypy>=1.11          타입 검사 (2주)
line_profiler>=4.1  줄 단위 프로파일 (9주)
py-spy>=0.3.14      샘플링 프로파일 (9주)
snakeviz>=2.2       프로파일 시각화 (7주)
```

`#`으로 시작하는 줄은 주석이다. `>=`는 "이 버전 이상"이라는 뜻이다.

가상 환경은 강의 자료 폴더 안의 `.venv` 폴더에 만들어진다. "켠다(activate)"는 것은 지금 열린 터미널에서 `python` 명령이 이 폴더의 Python을 가리키게 하는 것이다. 터미널을 새로 열 때마다 다시 켜야 한다.

### 따라 하기

1. uv를 설치하고 터미널을 새로 연다.

   ```sh
   # macOS, Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   ```powershell
   # Windows PowerShell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   ```sh
   uv --version
   ```

2. 강의 자료 폴더로 이동해 Python 3.12 가상 환경을 만든다. 컴퓨터에 3.12가 없으면 uv가 내려받는다.

   ```sh
   cd 강의자료폴더
   uv venv --python 3.12
   ```

3. 가상 환경을 켠다. 프롬프트 앞에 `(.venv)` 같은 표시가 붙으면 성공이다.

   ```sh
   source .venv/bin/activate        # macOS, Linux
   .venv\Scripts\activate           # Windows
   ```

4. 도구를 설치하고 확인한다.

   ```sh
   uv pip install -r requirements.txt
   python --version
   python -m pytest --version
   ruff --version
   mypy --version
   ```

5. VS Code에서 강의 자료 폴더를 연다. 확장 "Python"(Microsoft)을 설치하고, 명령 팔레트(Ctrl+Shift+P)에서 "Python: Select Interpreter"를 골라 `.venv`의 Python을 선택한다.

6. Git 사용자 정보를 설정하고, 강의 자료 폴더가 Git 저장소인지 확인한다.

   ```sh
   git config --global user.name "홍길동"
   git config --global user.email "학교메일주소"
   git status
   ```

   `not a git repository`가 나오면(압축 파일로 받은 경우) 저장소를 만들고 첫 커밋을 한다.

   ```sh
   git init
   git add .
   git commit -m "1주차 시작"
   ```

   `.gitignore`에 `.venv/`가 적혀 있어 가상 환경은 커밋되지 않는다. `git status`에 `.venv`가 보이지 않는지 확인한다.

7. 첫 실습 폴더에서 테스트를 실행한다. 실습 4에서 쓸 테스트 파일이 따로 있으므로 이번에는 파일 이름을 지정한다.

   ```sh
   cd labs/week01/starter
   python -m pytest -q test_grades.py
   ```

   `20 passed`가 나오면 환경 준비가 끝났다.

**uv를 쓸 수 없는 경우**: `python -m venv .venv`로 가상 환경을 만들고, 켠 뒤 `python -m pip install -r requirements.txt`로 설치한다. 이후 과정은 같다.

**매 수업 시작 시**: 터미널을 열고 강의 자료 폴더로 이동해 3번(가상 환경 켜기)만 다시 한다.

### 확인

- `python -m pytest`와 그냥 `pytest`는 어떻게 다른가? 가상 환경을 켜지 않은 터미널에서 `python -m pytest --version`을 실행하면 어떻게 되는가?
- `.venv` 폴더를 Git에 올리지 않는 이유는 무엇인가? 다른 사람이 같은 환경을 만들려면 무엇이 있으면 되는가?

---

## 실습 2. 가독성 재기: 읽는 시간과 문제 목록 (20분)

### 이론 연결

- 1.2: 가독성은 "처음 보는 사람이 질문에 답하는 데 걸리는 시간"으로 잰다.
- 1.3, 1.4: 의미 없는 이름, 마법의 수, 같은 규칙의 중복, 뒤섞인 입출력은 우발적 복잡도다.

### 예제 설명

두 모듈은 같은 일을 한다. 점수 하나를 등급(A~F)으로 바꾸는 `letter_grade`와, 점수 목록의 평균과 등급별 인원을 돌려주는 `summarize`다. 등급 기준은 90점 이상 A, 80점 이상 B, 70점 이상 C, 60점 이상 D, 그 아래는 F다. 실습 1에서 본 대로 두 모듈은 같은 테스트 20개를 모두 통과한다. 이 실습에서는 실행하지 않고 **읽기만** 해서 질문에 답하고, 걸린 시간을 잰다.

### 코드 설명

A의 `summarize`에서 읽기를 어렵게 만드는 부분은 다음과 같다. 이 설명은 실습을 끝낸 뒤에 자기 목록과 비교할 때 읽는다.

```python
def summarize(l):
    t = 0
    c = [0, 0, 0, 0, 0]
    ...
    r = {"A": c[0], "B": c[1], "C": c[2], "D": c[3], "F": c[4]}
    print("평균", t / len(l))
    return round(t / len(l), 1), r
```

- `l`, `t`, `c`, `r`, `i`는 무엇을 담는지 말해 주지 않는다. `l`은 숫자 `1`과도 헷갈린다.
- `c[0]`이 A 등급 인원이라는 사실은 맨 아래 사전을 읽어야 알 수 있다.
- 90, 80, 70, 60이 `letter_grade`와 `summarize`에 따로 적혀 있다. 같은 규칙이 두 곳에 있다.
- 결과를 돌려주면서 화면에도 출력한다. 다른 프로그램에서 이 함수를 쓰면 원하지 않는 출력이 섞인다.

B는 등급 기준을 `GRADE_CUTOFFS` 표 한 곳에 두고, `summarize`가 학생마다 `letter_grade`를 불러 등급을 센다. 규칙이 한 곳에만 있다.

### 따라 하기

1. 반을 둘로 나눈다. 한쪽은 A를 먼저, 다른 쪽은 B를 먼저 읽는다. 먼저 읽은 쪽에서 얻은 이해가 다음 쪽 읽기를 돕기 때문에 순서를 섞어 공정하게 한다.

2. 첫 번째 파일을 열고 시간을 재면서 다섯 질문에 답한다. **실행하지 않는다.** 답마다 확신 정도(상, 중, 하)도 적는다.

   | # | 질문 | A의 답 | 확신 | B의 답 | 확신 |
   |---|---|---|---|---|---|
   | 1 | 85점은 무슨 등급인가? | | | | |
   | 2 | D 등급을 받는 가장 낮은 점수는? | | | | |
   | 3 | `summarize`는 화면에 무언가를 출력하는가? | | | | |
   | 4 | 평균은 소수 몇째 자리까지 나오는가? | | | | |
   | 5 | 빈 목록을 넣으면 어떻게 되는가? | | | | |
   | | **걸린 시간** | 분 | | 분 | |

3. 두 번째 파일로 같은 질문에 답한다.

4. A에서 읽기를 어렵게 만든 곳을 줄 번호와 함께 적는다. 분류는 이름, 마법의 수, 중복, 숨은 규칙(위치나 순서에만 담긴 의미), 부수 효과로 한다.

5. 자동 검사 도구가 찾는 문제와 비교한다. `--select`는 기본 규칙 외에 마법의 수(PLR2004)와 헷갈리는 이름(E741) 규칙을 켠다.

   ```sh
   ruff check --select PLR2004,E741 grades_a.py grades_b.py
   ```

   A에서 9건, B에서 0건이 나온다. 4번 목록 중 도구가 찾은 것에 표시한다.

### 확인

- A와 B를 읽는 데 걸린 시간은 각각 얼마인가? 반 전체로 모았을 때 "A 먼저" 집단과 "B 먼저" 집단의 결과는 어떻게 달랐는가?
- 5번 질문에 확신 "상"으로 답했는가? 그 답은 실습 3에서 확인한다.
- 도구가 찾지 못한 문제는 무엇인가? 그 문제들은 왜 도구로 찾기 어려운가?

---

## 실습 3. 정확성 재기: 경계 입력 (20분)

### 이론 연결

- 1.2: 정확성은 정상 입력과 **경계 입력**으로 시험해서 잰다. 견고성은 잘못된 입력을 받았을 때 어떻게 행동하는가이다.
- 1.3: 정상 입력에서 같은 답을 내는 두 코드도 정상 입력 바깥에서 갈린다.

### 예제 설명

두 모듈은 주어진 테스트를 모두 통과했다. 테스트가 시험한 입력은 모두 0~100 사이의 정수이고 목록이 비어 있지 않다. 이 실습에서는 테스트가 다루지 않은 입력(빈 목록, 범위 밖 점수, 소수, 정확히 경계에 걸친 점수)을 넣어 본다.

### 코드 설명

`check_inputs.py`는 입력 여섯 가지를 두 모듈에 똑같이 넣고 결과를 나란히 출력한다.

```python
CASES = [
    ("보통 입력", [95, 85, 75]),
    ("빈 목록", []),
    ("80점 한 명", [80]),
    ("범위 밖 101점", [101]),
    ("음수 -5점", [-5]),
    ("소수 89.5점", [89.5]),
]
```

```python
def run(module, scores):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            average, distribution = module.summarize(scores)
        letters = [module.letter_grade(score) for score in scores]
        ...
        return f"평균 {average} / 분포 {counted} / 개별 등급 {letters}"
    except Exception as error:
        return f"{type(error).__name__}: {error}"
```

- `summarize`로 평균과 분포를 구하고, 같은 점수를 `letter_grade`로 한 명씩 매긴 등급도 함께 보여 준다. 두 결과는 서로 맞아야 한다.
- `redirect_stdout`은 A가 안에서 하는 `print`를 감춘다.
- 예외가 나면 예외 종류와 메시지를 출력한다. 비교용 도구라서 어떤 예외든 잡는다.

### 따라 하기

1. 실행하기 전에 여섯 입력에 대해 A와 B가 어떻게 행동할지 **예측을 먼저 적는다.**

2. 실행한다.

   ```sh
   python check_inputs.py
   ```

3. 표를 채운다. 판정은 "올바름", "알아보기 어려운 실패"(원인을 짐작하기 어려운 예외), "조용한 오류"(틀린 값을 아무 말 없이 돌려줌), "명확한 거부"(무엇이 잘못됐는지 알려 주는 예외) 중 하나다.

   | 입력 | 예측 | A 결과 | A 판정 | B 결과 | B 판정 |
   |---|---|---|---|---|---|
   | 보통 입력 | | | | | |
   | 빈 목록 | | | | | |
   | 80점 한 명 | | | | | |
   | 범위 밖 101점 | | | | | |
   | 음수 -5점 | | | | | |
   | 소수 89.5점 | | | | | |

4. "80점 한 명"의 A 결과를 자세히 본다. `summarize`의 분포와 `letter_grade`의 개별 등급이 같은가? 다르다면 A의 코드에서 원인이 되는 줄을 찾아 적는다. **고치지는 않는다.** 실습 4에서 다룬다.

5. 이 불일치를 테스트로 고정한다. `test_grades.py` 맨 아래에 다음을 붙여 넣고 실행한다.

   ```python
   def test_distribution_agrees_with_letter_grade(grades):
       """분포는 학생 한 명씩 letter_grade로 매긴 등급을 센 것과 같아야 한다."""
       scores = [90, 80, 70, 60, 59]
       _, distribution = grades.summarize(scores)
       for letter in set(distribution) | {grades.letter_grade(score) for score in scores}:
           expected = sum(1 for score in scores if grades.letter_grade(score) == letter)
           assert distribution.get(letter, 0) == expected, letter
   ```

   ```sh
   python -m pytest -q test_grades.py
   ```

   `1 failed, 21 passed`가 나온다. 실패한 것은 A다.

### 확인

- 실습 2의 5번 질문(빈 목록) 답은 맞았는가?
- A의 불일치는 실습 2에서 찾은 문제 중 어느 분류와 관련이 있는가? B에서는 같은 결함이 왜 생길 수 없는가?
- "조용한 오류"와 "명확한 거부" 중 어느 쪽이 더 나쁜가? 성적 처리 프로그램의 사용자 입장에서 설명하라.
- 주어진 테스트 20개가 모두 통과했는데도 결함이 있었다. 테스트에 대해 무엇을 알 수 있는가?

---

## 실습 4. 변경 용이성 재기: 요구사항 변경과 커밋 (30분)

### 이론 연결

- 1.2: 변경 용이성은 "요구사항 하나를 바꿀 때 고치는 곳과 줄 수"로 잰다.
- 1.5: 커밋은 한 가지 일만 담는다. `git show --stat`으로 변경 크기를 객관적으로 잰다.

### 예제 설명

학과에서 등급 규칙을 바꾸기로 했다.

> **변경 요청**: 95점 이상은 A+ 등급으로 한다. 나머지 기준은 그대로다.

`test_change_request.py`가 이 요구사항을 테스트로 적어 두었다. 지금은 두 모듈 모두 실패한다. 브랜치를 만들어 A와 B를 각각 고치고, 고칠 때마다 커밋해서 변경 크기를 비교한다.

### 코드 설명

```python
@pytest.mark.parametrize(("score", "letter"), [(100, "A+"), (95, "A+"), (94, "A"), (90, "A"), (89, "B")])
def test_letter_grade_with_a_plus(grades, score, letter):
    assert grades.letter_grade(score) == letter


def test_summarize_with_a_plus(grades):
    _, distribution = grades.summarize([100, 95, 94, 80, 50])
    assert distribution == {"A+": 2, "A": 1, "B": 1, "C": 0, "D": 0, "F": 1}
```

- 경계(95, 94)를 포함해 등급을 확인하고, 분포에 `"A+"` 칸이 생겼는지 확인한다.
- 분포의 80점이 B로 세어져야 한다는 점에 주의한다. 실습 3에서 찾은 불일치가 여기서 다시 드러난다.

Git 명령은 다음 다섯 개를 쓴다.

| 명령 | 하는 일 |
|---|---|
| `git switch -c aplus` | `aplus`라는 브랜치를 만들고 그리로 옮긴다 |
| `git add 파일` | 다음 커밋에 넣을 변경을 고른다 |
| `git commit -m "메시지"` | 고른 변경을 하나의 커밋으로 기록한다 |
| `git show --stat HEAD` | 방금 커밋에서 바뀐 파일과 추가·삭제된 줄 수를 보여 준다 |
| `git log --oneline` | 커밋 목록을 한 줄씩 보여 준다 |

### 따라 하기

1. 지금 상태를 확인하고 브랜치를 만든다. 실습 3에서 고친 `test_grades.py`는 먼저 커밋해 둔다.

   ```sh
   python -m pytest -q test_change_request.py     # 6 failed, 6 passed
   git add test_grades.py
   git commit -m "분포와 개별 등급의 일관성 테스트 추가"
   git switch -c aplus
   ```

2. **A의 불일치를 먼저 고친다.** 실습 3에서 찾은 80점 불일치는 변경 요청과 별개의 일이므로 따로 고치고 따로 커밋한다. 고치지 않고 A+를 추가하면 변경 요청 테스트가 80점 때문에 계속 실패한다.

   ```sh
   python -m pytest -q -k agrees            # A의 일관성 테스트가 통과해야 한다
   git add grades_a.py
   git commit -m "A의 80점 등급 불일치 수정"
   ```

3. **A에 A+를 추가한다.** 고치기 전에 "몇 곳을 고쳐야 할지" 예측을 적는다. 고친 뒤 A의 테스트만 실행한다.

   ```sh
   python -m pytest -q test_change_request.py -k grades_a
   ```

   통과하면 커밋하고 변경 크기를 적는다.

   ```sh
   git add grades_a.py
   git commit -m "A 버전에 A+ 등급 추가"
   git show --stat HEAD
   ```

4. **B에 A+를 추가한다.** 같은 방법으로 예측, 수정, 테스트, 커밋, 크기 확인을 한다.

   ```sh
   python -m pytest -q test_change_request.py -k grades_b
   git add grades_b.py
   git commit -m "B 버전에 A+ 등급 추가"
   git show --stat HEAD
   ```

5. 표를 채운다. 2번의 불일치 수정은 변경 요청이 아니므로 세지 않는다.

   | | 예측한 수정 위치 수 | 실제로 고친 위치 수 | 추가 줄 | 삭제 줄 | 고치다 생긴 실수 |
   |---|---|---|---|---|---|
   | A | | | | | |
   | B | | | | | |

6. 전체 테스트를 실행한다. `test_grades.py`의 일부 테스트는 A+ 신설 때문에 기대값이 달라져 실패한다. 어느 테스트가 왜 실패하는지 적고, 요구사항에 맞게 기대값을 고친 뒤 커밋한다.

   ```sh
   python -m pytest -q
   ```

7. 커밋 목록을 확인한다. 이번 실습에서 만든 커밋이 다섯 개(일관성 테스트, 불일치 수정, A의 A+, B의 A+, 기대값 수정)인지 본다.

   ```sh
   git log --oneline
   ```

### 확인

- A에서 "A 등급 인원"이 리스트의 몇 번째 칸에 있었는가? A+를 넣을 때 그 위치 규칙 때문에 실수할 뻔한 곳이 있었는가?
- 불일치 수정과 A+ 추가를 한 커밋에 넣었다면, 나중에 "A+ 기능만 되돌려 달라"는 요청이 왔을 때 무엇이 문제가 되는가?
- 6번에서 기존 테스트의 기대값을 고친 것은 "테스트를 통과시키려고 테스트를 고친 것"과 무엇이 다른가?
- 다음 변경 요청이 "F 기준을 60점에서 50점으로"라면 A와 B에서 각각 몇 곳을 고쳐야 하는가?

---

## 정리와 제출 (20분)

1. 마지막으로 확인한다.

   ```sh
   python -m pytest -q
   ruff check grades_b.py
   git status
   ```

2. 다음을 제출한다(제출 방법은 강사 안내를 따른다).
   - 실습 1의 4번 출력(도구 버전 네 줄)
   - 실습 2의 읽기 기록표와 A의 문제 목록
   - 실습 3의 경계 입력 표
   - 실습 4의 변경 크기 표와 `git log --oneline` 출력
   - 각 실습의 확인 질문 답

3. 세 기준으로 A와 B를 비교하는 문단을 하나 쓴다. 각 기준마다 **오늘 잰 숫자**를 근거로 든다.

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 환경 | 15% | 도구 네 가지가 설치되어 있고 첫 커밋이 있다 |
| 가독성 기록 | 20% | 시간과 확신이 기록되어 있고, 문제 목록이 분류와 줄 번호를 갖췄다 |
| 정확성 기록 | 20% | 예측이 실행 전에 적혀 있고 판정이 근거와 맞다 |
| 변경 기록 | 25% | 커밋이 한 가지 일씩 나뉘어 있고 변경 크기가 기록되어 있다 |
| 비교 문단과 확인 질문 | 20% | 세 기준마다 숫자 근거가 있다 |

### 더 해 보기

- A를 B처럼 등급 표 하나를 쓰도록 다시 쓴다. 변경 요청 테스트와 기존 테스트가 그대로 통과하는지 확인하고, 이 변경도 커밋 하나로 남긴다. 다음 주에 다루는 "구조 고치기"의 예고편이다.
- A의 `print`를 없애면 어떤 사용자가 불편해지는가? 그래도 없애야 한다면 그 출력은 어디로 옮겨야 하는가?

## 강사용 자료

예시 풀이와 기대 결과는 [`labs/week01/solution/`](../../labs/week01/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
