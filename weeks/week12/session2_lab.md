---
title: 12주차 Session 2 (실습) - 성적 보고서에 생성 패턴 적용하기
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 12주차 Session 2 (실습, 2시간): 성적 보고서에 생성 패턴 적용하기

[Session 1 (이론)](session1_theory.md) · [교재 안내](../../TEXTBOOKS.md) · [팀 프로젝트 안내](../../PROJECT.md)

## 실습 개요

성적 보고서 프로그램의 네 군데를 생성 패턴으로 고친다. 파일마다 위쪽에 지금 쓰는 코드가 있고 아래쪽에 새 설계의 뼈대가 있다(실습 3, 4는 파일 하나를 직접 고친다). 학생은 뼈대를 채우고, 지금 쓰는 코드가 새 설계를 쓰게 바꾼다. 실습마다 테스트 파일 하나를 통과시킨다.

모든 실습은 **이론 연결 → 예제 설명 → 코드 설명 → 따라 하기 → 확인** 순서다.

| 실습 | 내용 | 대응 이론 | 통과시킬 테스트 | 시간 |
|---|---|---|---|---|
| 준비 | 파일 확인, 처음 상태 | | | 5분 |
| 실습 1 | 내보내기 형식 팩토리 | 12.2 | `test_exporters.py` (14개) | 25분 |
| 실습 2 | 문서 양식 공장 | 12.3 | `test_documents.py` (7개) | 20분 |
| 실습 3 | 보고서 설정과 빌더 | 12.4 | `test_report_builder.py` (14개) | 25분 |
| 실습 4 | 싱글턴 번호기 걷어내기 | 12.5 | `test_numbering.py` (4개) | 15분 |
| 팀 점검 | | | | 20분 |
| 정리 | 제출 | | | 10분 |

## 준비 (5분)

1주차에 만든 수업용 가상 환경을 켠 상태에서 진행한다.

```
labs/week12/starter/
├── rows.py                  성적 한 줄(Row)과 표본 4명. 고치지 않는다
├── exporters.py             실습 1
├── documents.py             실습 2
├── report_builder.py        실습 3
├── numbering.py             실습 4
├── singleton_check.py       실습 4의 1단계에서만 쓰는 테스트
├── test_exporters.py        실습 1
├── test_documents.py        실습 2
├── test_report_builder.py   실습 3
└── test_numbering.py        실습 4
```

처음 상태를 확인한다.

```sh
cd labs/week12/starter
python -m pytest -q
```

`30 failed, 9 passed`가 나온다. 통과하는 9개는 지금 동작을 고정하는 테스트다(실습 1의 7개, 실습 2의 2개). 이 9개는 실습이 끝날 때까지 계속 통과해야 한다. `singleton_check.py`는 이름이 `test_`로 시작하지 않으므로 여기서는 실행되지 않는다.

---

## 실습 1. 내보내기 형식 팩토리 (25분)

### 이론 연결

- 12.2: 무엇을 만들지 고르는 결정을 `make_exporter` 한 곳에 모은다. 형식마다 클래스를 두고 모두 `Exporter` 약속을 지킨다.
- 12.2 등록 데코레이터와 11.2 개방-폐쇄 원칙: 새 형식은 클래스를 더하고 `@register`로 등록하는 것으로 끝난다.
- 6주차: 구조를 바꾸기 전에 지금 동작을 테스트로 고정한다. `test_exporters.py`의 앞쪽 7개가 그 일을 한다.

### 예제 설명

`exporters.py` 위쪽의 `export`, `extension_for`는 지금 프로그램 곳곳에서 쓰는 함수이고, 둘 다 형식을 묻는 if 사슬이다. 아래쪽 새 설계에서는 `CsvExporter`가 채워져 있고 `JsonExporter`, `MarkdownExporter`, `make_exporter`가 비어 있다. 비어 있는 곳을 채운 뒤 TSV 형식을 더하고, 마지막으로 위쪽 두 함수가 팩토리를 쓰게 바꾼다. 위쪽 함수의 이름과 서명은 그대로 두므로, 이 함수를 부르는 다른 코드는 고칠 필요가 없다.

### 코드 설명

```python
EXPORTERS: dict[str, type[Exporter]] = {}

T = TypeVar("T", bound=Exporter)


def register(fmt: str) -> Callable[[type[T]], type[T]]:
    def decorate(cls: type[T]) -> type[T]:
        EXPORTERS[fmt] = cls
        return cls

    return decorate


@register("csv")
class CsvExporter:
    extension = ".csv"

    def export(self, rows: list[Row]) -> str:
        lines = ["name,score"] + [f"{row.name},{row.score:.1f}" for row in rows]
        return "\n".join(lines)
```

- `type[Exporter]`는 "`Exporter` 약속을 지키는 클래스"라는 뜻이다. 등록부에는 객체가 아니라 클래스를 넣는다. 객체는 `make_exporter`가 필요할 때마다 만든다.
- `register("csv")`는 데코레이터를 돌려주는 함수다. 클래스 위에 `@register("csv")`를 붙이면 클래스를 정의한 직후 `decorate(CsvExporter)`가 불려 등록부에 올라간다.
- `TypeVar("T", bound=Exporter)`는 "`Exporter` 약속을 지키는 어떤 클래스든"이라는 뜻이다. 약속을 지키지 않는 클래스에 `@register`를 붙이면 mypy가 알려 준다(따라 하기 3).
- `extension = ".csv"`는 클래스 속성이다. 모든 CSV 내보내기 객체가 같은 값을 쓴다.

테스트 파일 끝에는 `exporters.py`를 고치지 않고 테스트 안에서 형식을 하나 더하는 테스트가 있다.

```python
def test_format_added_from_outside(monkeypatch):
    monkeypatch.setitem(EXPORTERS, "txt", PlainTextExporter)
    assert make_exporter("txt").export(TWO_ROWS) == "김하늘: 91.3점\n이도윤: 78.0점"
```

`monkeypatch.setitem`으로 넣은 항목은 테스트가 끝나면 지워진다. 왜 그렇게 해야 하는지는 실습 4에서 다룬다.

### 따라 하기

1. 처음 상태를 본다.

   ```sh
   python -m pytest -q test_exporters.py
   ```

   `7 failed, 7 passed`다.

2. `JsonExporter.export`, `MarkdownExporter.export`, `make_exporter`를 채운다. 앞의 둘은 위쪽 `export` 함수의 해당 부분을 옮기면 된다. `make_exporter`는 등록부에서 클래스를 찾아 객체를 만들어 돌려주고, 없으면 docstring에 적힌 모양의 메시지로 `ValueError`를 던진다. 가능한 형식은 `sorted(EXPORTERS)`로 이름순으로 만든다.

   ```sh
   python -m pytest -q test_exporters.py
   ```

   `2 failed, 12 passed`가 되어야 한다. 남은 두 개는 TSV 형식에 관한 테스트다.

3. 파일 끝에 TSV 형식 클래스를 더한다. 첫 줄은 `name`과 `score`를 탭(`\t`)으로 잇고, 그다음 줄부터는 이름과 점수(소수 첫째 자리)를 탭으로 잇는다. 확장자는 `.tsv`다. `make_exporter`와 위쪽 함수는 건드리지 않는다.

   ```sh
   python -m pytest -q test_exporters.py
   ```

   `1 failed, 13 passed`다. 남은 `test_old_functions_know_new_format`은 위쪽 함수가 아직 if 사슬이어서 TSV를 모르기 때문에 실패한다.

   mypy 실험: 방금 만든 클래스의 메서드 이름을 일부러 `exprot`로 바꾸고 `mypy exporters.py`를 실행한다. 다음과 같은 오류가 난다(줄 번호는 다를 수 있다). 확인했으면 이름을 되돌린다.

   ```
   exporters.py:119: error: Value of type variable "T" of function cannot be "TsvExporter"  [type-var]
   ```

4. 위쪽 두 함수의 몸통을 팩토리 호출 한 줄로 바꾼다.

   ```python
   def export(rows: list[Row], fmt: str) -> str:
       """성적 목록을 fmt 형식의 문자열로 바꾼다. 점수는 소수 첫째 자리까지."""
       return make_exporter(fmt).export(rows)
   ```

   `extension_for`도 같은 방식으로 바꾼다. 테스트가 `14 passed`가 되고, 처음부터 통과하던 7개가 여전히 통과하는지 확인한다. 모르는 형식을 넣어 본다.

   ```sh
   python -c "from exporters import export; from rows import SAMPLE_ROWS; export(SAMPLE_ROWS, 'pdf')"
   ```

   마지막 줄이 `ValueError: 지원하지 않는 형식: pdf (가능한 형식: csv, json, md, tsv)`이다.

5. 커밋한다.

   ```sh
   git add exporters.py
   git commit -m "12주차: 내보내기 형식을 팩토리와 등록부로 정리, TSV 추가"
   ```

### 확인

- 처음 코드에 TSV를 넣으려 했다면 어디를 고쳐야 했는가? 새 설계에서 TSV를 넣을 때 고친 곳과 비교하라.
- 4번의 오류 메시지에 `tsv`가 들어 있다. 메시지를 만드는 코드를 고치지 않았는데 들어간 이유는 무엇인가?
- `test_format_added_from_outside`는 `exporters.py`를 고치지 않고 형식을 더했다. 실제 프로그램에서 이런 방식이 쓸모 있는 경우를 하나 들어라.
- 형식이 CSV 하나뿐이고 늘어날 계획도 없다면 이 구조를 쓰는 것이 좋은가? 12.1의 "패턴을 쓰려고 문제를 찾지 않는다"에 비추어 답하라.

---

## 실습 2. 문서 양식 공장 (20분)

### 이론 연결

- 12.3: 제목, 표, 꼬리말을 양식별로 한 벌씩 만드는 공장(추상 팩토리)을 둔다. 양식은 공장을 고를 때 한 번만 정한다.
- 12.3 "가족 추가와 부분 추가는 다르다": 약속에 부분 종류를 더하면 모든 공장을 고쳐야 한다. mypy로 확인한다.
- 3주차: 모르는 값을 받으면 조용히 넘어가지 않고 알린다.

### 예제 설명

`documents.py` 위쪽의 `render_document`에는 결함이 두 개 있다. HTML 문서의 꼬리말이 마크다운(`> 작성: 홍길동`)이고, 모르는 양식 이름을 받으면 HTML을 만든다. 아래쪽 새 설계에서 마크다운 가족(부분 세 개와 공장)은 완성되어 있고, HTML 가족은 제목과 표만 있다. 꼬리말과 공장, 그리고 공장을 쓰는 `build_document`를 채운 뒤 `render_document`가 공장을 쓰게 바꾼다.

### 코드 설명

```python
class DocumentFactory(Protocol):
    def heading(self, text: str) -> Part: ...

    def table(self, rows: list[Row]) -> Part: ...

    def footer(self, author: str) -> Part: ...


@dataclass(frozen=True)
class MarkdownFooter:
    author: str

    def render(self) -> str:
        return f"> 작성: {self.author}"


FACTORIES: dict[str, Callable[[], DocumentFactory]] = {
    "markdown": MarkdownFactory,
    "html": HtmlFactory,
}
```

- 부분 클래스는 값 하나를 갖고 `render()`로 자기 모습을 그리는 작은 불변 객체다(10주차의 `frozen=True`).
- `FACTORIES`의 값은 "부르면 `DocumentFactory`를 돌려주는 것", 곧 공장 클래스다. mypy는 사전에 넣는 클래스마다 약속의 메서드를 모두 갖추었는지 검사한다.
- `html.escape`는 `<`, `>`, `&`를 `&lt;`, `&gt;`, `&amp;`로 바꾼다. HTML 부분은 이름, 제목, 작성자 같은 입력을 그대로 넣지 않고 반드시 이스케이프한다. 이름이 `<b>`인 학생이 있어도 문서가 깨지지 않는다.

### 따라 하기

1. 처음 상태를 본다.

   ```sh
   python -m pytest -q test_documents.py
   ```

   `5 failed, 2 passed`다. `test_html_document`의 실패 메시지에서 마크다운 꼬리말을 찾는다.

2. `HtmlFooter`를 만든다. 모양은 `<p>작성: 홍길동</p>`이고 작성자 이름은 `escape`한다. `HtmlHeading`을 본떠 `@dataclass(frozen=True)`로 만든다. 이어서 `HtmlFactory`의 세 메서드가 HTML 부분을 돌려주게 채운다. 테스트는 `3 failed, 4 passed`가 된다.

3. `build_document`를 채운다. 공장에서 부분 세 개를 받아 각각 `render()`한 결과를 빈 줄 하나(`"\n\n"`)로 잇는다. 양식을 묻는 코드가 들어가면 안 된다. `2 failed, 5 passed`가 된다.

4. `render_document`의 몸통을 바꾼다. `FACTORIES`에서 공장 클래스를 찾고, 없으면 `ValueError`("지원하지 않는 양식: pdf (가능한 양식: html, markdown)" 모양)를 던지고, 있으면 공장을 만들어 `build_document`에 넘긴다. 실습 1의 `make_exporter`와 같은 모양이다. `7 passed`가 된다.

5. 커밋한다.

   ```sh
   git commit -am "12주차: 문서 양식을 공장으로 한 벌씩 만들게 수정"
   ```

6. 부분 종류를 더하는 실험이다. `DocumentFactory`에 평균 줄을 만드는 메서드를 한 줄 더한다.

   ```python
       def summary(self, rows: list[Row]) -> Part: ...
   ```

   `mypy documents.py`를 실행한다(줄 번호는 다를 수 있다).

   ```
   documents.py:134: error: Dict entry 0 has incompatible type "str": "type[MarkdownFactory]"; expected "str": "Callable[[], DocumentFactory]"  [dict-item]
   documents.py:135: error: Dict entry 1 has incompatible type "str": "type[HtmlFactory]"; expected "str": "Callable[[], DocumentFactory]"  [dict-item]
   Found 2 errors in 1 file (checked 1 source file)
   ```

   확인했으면 5번에서 커밋한 상태로 되돌린다.

   ```sh
   git restore documents.py
   ```

### 확인

- 새 설계에서 HTML 문서에 마크다운 꼬리말이 섞이게 하려면 어떤 코드를 써야 하는가? 그런 코드를 실수로 쓰기 쉬운가?
- 6번에서 mypy가 짚은 곳은 무엇을 뜻하는가? 양식이 다섯 개였다면 몇 곳을 고쳐야 하는가?
- 일반 텍스트 양식을 더하려면 무엇을 새로 만들고, 기존 코드의 어디를 고쳐야 하는가?

---

## 실습 3. 보고서 설정과 빌더 (25분)

### 이론 연결

- 12.4: 비슷한 인자가 여러 개 이어지면 순서를 바꿔 써도 오류가 나지 않는다. 키워드 전용 인자, 기본값, 불변 객체, 만들 때 검사로 막는다.
- 12.4 빌더: 재료가 차례로 들어올 때 단계마다 검사하고, 마지막에 불변인 완성품을 만든다.
- 10주차: `frozen=True` 데이터클래스와 `__post_init__`의 불변식.

### 예제 설명

`report_builder.py`의 `Report`는 인자 일곱 개를 위치로 받는다. `make_sample_report`의 docstring은 "점수 높은 순으로 상위 3명. 평균은 보이지 않는다"인데, 실제로 만든 보고서는 다르다. 먼저 `Report`를 키워드로만 만들 수 있는 불변 객체로 바꾸고, 표본 보고서를 고친다. 그다음 성적을 한 줄씩 받는 `ReportBuilder`를 완성한다. 빌더를 쓰는 `report_from_lines`는 이미 작성되어 있다.

### 코드 설명

```python
def report_from_lines(title: str, lines: list[str]) -> Report:
    builder = ReportBuilder(title)
    for number, line in enumerate(lines, start=1):
        try:
            name, score = line.split(",")
            builder.add_row(name.strip(), float(score))
        except ValueError as error:
            raise ValueError(f"{number}번째 줄 {line!r}: {error}") from error
    return builder.build()
```

- `enumerate(lines, start=1)`은 1부터 센 줄 번호를 함께 준다.
- 쉼표가 없으면 `name, score = ...`에서, 숫자가 아니면 `float`에서, 점수가 범위를 벗어나면 `add_row`에서 `ValueError`가 난다. 셋 모두 줄 번호를 붙여 다시 던진다. `from error`는 원래 예외를 연결해 둔다(3주차).
- 빌더가 줄을 받을 때마다 검사하므로, 잘못된 줄에서 바로 멈추고 그 줄을 알린다.

`ReportBuilder`의 뼈대에는 필드와 메서드 서명이 있다. 설정 메서드는 모두 `Self`를 돌려준다. 자기 자신(`self`)을 돌려주면 된다.

### 따라 하기

1. 결함을 확인한다.

   ```sh
   python report_builder.py
   python -m pytest -q test_report_builder.py
   ```

   출력은 다음과 같고, 테스트는 `14 failed`다.

   ```
   2026-1 프로그래밍 방법론 (작성: 홍길동)
   최지우 66.4
   이도윤 78.0
   박서준 85.6
   평균 80.3
   ```

   docstring과 다른 점 두 가지를 적고, `make_sample_report`의 인자 중 어느 것이 뒤바뀌었는지 찾는다.

2. `Report`를 `@dataclass(frozen=True, kw_only=True)`로 바꾼다. `__init__`을 지우고 필드를 선언한다.

   | 필드 | 타입 | 기본값 |
   |---|---|---|
   | `title` | `str` | 없음(필수) |
   | `rows` | `tuple[Row, ...]` | 없음(필수) |
   | `author` | `str` | `"익명"` |
   | `sort_by` | `str` | `"name"` |
   | `descending` | `bool` | `False` |
   | `top` | `int \| None` | `None` |
   | `show_average` | `bool` | `False` |

   `__post_init__`에서 네 가지를 검사해 `ValueError`를 던진다. 제목이 비었을 때, 성적이 한 줄도 없을 때, `sort_by`가 `"name"`이나 `"score"`가 아닐 때, `top`이 1보다 작을 때다. `visible_rows`, `average`, `render`는 그대로 둔다.

   바꾼 직후 다시 실행한다.

   ```sh
   python report_builder.py
   mypy report_builder.py
   ```

   실행은 `TypeError: Report.__init__() takes 1 positional argument but 8 were given`으로 실패하고, mypy는 같은 줄을 `Too many positional arguments for "Report"`로 짚는다. 위치 인자로 부르는 곳이 모두 드러난다.

3. `make_sample_report`를 키워드 인자로 다시 쓴다. `rows`에는 `tuple(SAMPLE_ROWS)`를 넘긴다. 실행 결과가 다음과 같아야 한다.

   ```
   2026-1 프로그래밍 방법론 (작성: 홍길동)
   김하늘 91.3
   박서준 85.6
   이도윤 78.0
   ```

   테스트는 `5 failed, 9 passed`가 된다. 남은 다섯 개는 빌더 테스트다.

4. `ReportBuilder`를 채운다.

   | 메서드 | 할 일 |
   |---|---|
   | `add_row(name, score)` | 점수가 0~100이 아니면 `ValueError`(메시지에 `0~100`), 같은 이름이 이미 있으면 `ValueError`(메시지에 `중복`). 통과하면 `Row`를 더한다 |
   | `by_author`, `sorted_by`, `top`, `with_average` | 해당 필드를 바꾼다 |
   | `build()` | 모아 둔 값으로 `Report`를 키워드 인자로 만든다. `rows`는 튜플로 바꿔 넘긴다 |

   설정 값(정렬 기준, `top`)은 빌더에서 검사하지 않는다. `build()`에서 `Report`가 검사한다. 테스트가 `14 passed`가 되면 잘못된 줄이 섞인 입력을 넣어 본다.

   ```sh
   python -c "from report_builder import report_from_lines; report_from_lines('제목', ['김하늘,91.3', '이도윤,178', '박서준,85.6'])"
   ```

   마지막 줄이 `ValueError: 2번째 줄 '이도윤,178': 점수는 0~100이어야 합니다: 이도윤 178.0`이다.

5. 커밋한다.

   ```sh
   git commit -am "12주차: Report를 키워드 전용 불변 객체로, 빌더 추가"
   ```

### 확인

- 1번의 결함은 2번 이후에도 생길 수 있는가? 생긴다면 어떤 모양으로 생기는가?
- `sorted_by("age")`는 빌더가 아니라 `build()`에서 거절된다. 빌더의 `sorted_by`에서도 같은 검사를 하면 어떤 문제가 생기는가?
- `make_sample_report`는 빌더를 쓰지 않고 키워드 인자로 만들었다. 빌더로 바꾸는 것이 나은가? 12.4의 "그래도 빌더가 필요할 때"에 비추어 답하라.

---

## 실습 4. 싱글턴 번호기 걷어내기 (15분)

### 이론 연결

- 12.5: 싱글턴은 숨은 전역 상태다. 테스트끼리 간섭하고, 가짜로 바꿔 끼울 수 없고, 요구 변경을 막는다.
- 11.4, 11.5: 번호기는 조립 지점에서 하나 만들어 필요한 곳에 넘긴다(주입).

### 예제 설명

`singleton_check.py`로 테스트 간섭을 재현한 뒤, `numbering.py`의 번호기를 평범한 클래스로 바꾸고 `issue`가 번호기를 인자로 받게 한다. `test_numbering.py`에는 학과별 번호와, 다시 시작할 때 이어서 매기는 요구가 들어 있다.

### 코드 설명

```python
# singleton_check.py
def test_first_report_gets_number_one():
    assert issue("1학기 성적") == "R-0001 1학기 성적"


def test_numbers_increase_one_by_one():
    first = issue("중간고사")
    second = issue("기말고사")
    assert (first, second) == ("R-0001 중간고사", "R-0002 기말고사")
```

두 테스트 모두 "번호는 1부터 시작한다"고 가정한다. 테스트마다 새 번호기를 쓴다면 맞는 가정이다.

```python
# test_numbering.py
def test_departments_have_separate_numbers():
    cs, ee = ReportNumberer("CS"), ReportNumberer("EE")
    assert [issue("a", cs), issue("b", ee), issue("c", cs)] == ["CS-0001 a", "EE-0001 b", "CS-0002 c"]


def test_numbering_can_resume_after_restart():
    assert ReportNumberer(start=41).next_number() == "R-0042"
```

새 설계의 `ReportNumberer`는 머리글자(`prefix`, 기본 `"R"`)와 마지막으로 준 번호(`start`, 기본 0)를 받는다.

### 따라 하기

1. 같은 테스트를 세 가지 방법으로 실행한다. pytest는 명령줄에 준 순서대로 테스트를 실행한다.

   ```sh
   python -m pytest -q singleton_check.py::test_numbers_increase_one_by_one
   python -m pytest -q singleton_check.py
   python -m pytest -q singleton_check.py::test_numbers_increase_one_by_one singleton_check.py::test_first_report_gets_number_one
   ```

   결과는 차례로 `1 passed`, `1 failed, 1 passed`, `1 failed, 1 passed`다. 둘째와 셋째에서 **실패한 테스트가 서로 다르다.** 각각의 실패 메시지(받은 번호)를 적는다.

2. `numbering.py`를 고친다.

   - `_instance`와 `instance()`를 지운다.
   - `__init__(self, prefix: str = "R", start: int = 0)`으로 바꾸고 `next_number`가 `prefix`를 쓰게 한다.
   - `issue(title: str, numberer: ReportNumberer) -> str`로 바꾼다.
   - 맨 아래 실행 부분은 번호기를 하나 만들어 두 번의 `issue`에 넘기게 고친다.

3. 확인한다.

   ```sh
   python -m pytest -q test_numbering.py
   python -m pytest -q test_numbering.py::test_numbers_increase_one_by_one test_numbering.py::test_first_report_gets_number_one
   python numbering.py
   ```

   `4 passed`, `2 passed`가 나오고, 실행 결과는 `R-0001 중간고사 성적`, `R-0002 기말고사 성적` 두 줄이다. `singleton_check.py`는 이제 `issue`의 서명이 달라져 맞지 않는다. 할 일을 마쳤으니 지운다.

   ```sh
   git rm -q singleton_check.py
   ```

4. 폴더 전체를 확인한다.

   ```sh
   python -m pytest -q
   ruff check .
   mypy .
   ```

   `39 passed`, `All checks passed!`, `Success: no issues found`가 나와야 한다.

5. 커밋한다.

   ```sh
   git commit -am "12주차: 번호기를 싱글턴에서 주입 방식으로 변경"
   ```

### 확인

- 1번에서 실패한 테스트에는 결함이 있는가? 결함은 어디에 있는가?
- 테스트마다 `ReportNumberer._instance = None`으로 되돌리는 픽스처를 쓰면 1번의 세 명령은 모두 통과한다(해 보아도 좋다). 그래도 이 방법을 택하지 않는 이유를 11.1의 결합 종류와 "학과별 번호" 요구로 설명하라.
- 실습 1의 `EXPORTERS`도 프로그램에 하나뿐인 사전이다. 싱글턴 번호기와 무엇이 같고 무엇이 다른가? 실습 1의 테스트가 `monkeypatch.setitem`을 쓴 이유는?
- 9주차에 `lru_cache`를 붙인 함수의 캐시도 프로그램 전체가 공유한다. 이 캐시가 테스트 결과를 바꿀 수 있는 경우는 언제인가?

---

## 팀 점검 (20분)

[팀 프로젝트 안내](../../PROJECT.md)의 12주차 점검 항목을 준비해 보여 준다.

- 핵심 기능이 동작하는 모습과 테스트 실행 결과
- 생성 패턴 적용 후보: 프로젝트에서 객체를 만드는 곳을 모두 적고, 곳마다 다음을 점검한 표
  - 같은 조건을 묻는 if 사슬이 여러 곳에 있는가 (팩토리)
  - 함께 맞춰 써야 하는 객체 묶음이 있는가 (추상 팩토리)
  - 인자가 많거나 재료가 차례로 들어오는 객체가 있는가 (키워드 인자, 빌더)
  - 전역 객체나 모듈 수준의 바뀌는 상태가 있는가 (싱글턴의 문제)
- 적용하기로 한 것과 적용하지 않기로 한 것, 각각의 근거 한 문단. 쓰지 않기로 한 판단도 평가에 들어간다.

---

## 정리와 제출 (10분)

다음을 제출한다.

- 고친 네 파일과 `python -m pytest -q`(39개 통과), `ruff check .`, `mypy .` 결과
- 실습 1: 처음 코드와 새 설계에서 TSV를 넣을 때 고치는 곳의 비교
- 실습 2: 6번의 mypy 결과와 그 뜻
- 실습 3: 처음 출력, 뒤바뀐 인자, 2번 직후의 오류 메시지
- 실습 4: 1번 세 명령의 결과와 실패 메시지
- 각 실습의 확인 질문 답

### 채점 기준(안)

| 항목 | 비중 | 기준 |
|---|---|---|
| 팩토리 | 25% | 형식 선택이 `make_exporter` 한 곳에 있고, TSV를 팩토리와 기존 함수 수정 없이 더했으며, 기존 함수의 동작이 유지된다 |
| 추상 팩토리 | 20% | 양식이 공장 선택 한 번으로 정해지고, 모르는 양식을 거절하며, HTML 이스케이프를 지켰다 |
| 빌더 | 25% | `Report`가 키워드 전용 불변 객체이고 설정을 검사하며, 빌더는 단계별 검사만 하고 검사가 두 곳에 중복되지 않는다 |
| 싱글턴 제거 | 20% | 번호기를 주입받고, 테스트가 실행 순서와 무관하며, 학과별 번호와 이어 매기기를 지원한다 |
| 확인 질문 | 10% | |

### 더 해 보기

- 일반 텍스트 양식을 더한다. 제목은 그대로, 표는 `김하늘 91.3` 같은 줄들, 꼬리말은 `작성: 홍길동`이다. 그다음 `FACTORIES`도 실습 1처럼 등록 데코레이터로 채우게 바꾸어 본다.
- 1주차와 같은 방법으로 `pytest-randomly` 플러그인을 설치하면 pytest가 실행할 때마다 테스트 순서를 섞는다. 싱글턴 상태의 `numbering.py`(커밋 이력에서 꺼낼 수 있다)와 `singleton_check.py`로 여러 번 실행해 본다. 팀 프로젝트의 테스트도 섞어서 돌려 본다.

## 강사용 자료

예시 풀이와 단계별 기대 결과는 [`labs/week12/solution/`](../../labs/week12/solution/README.md)에 있다. 학생에게는 `starter` 폴더만 배포한다.
