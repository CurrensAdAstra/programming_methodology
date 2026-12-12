---
title: 12주차 Session 1 (이론) - 생성 패턴: 팩토리, 추상 팩토리, 빌더, 싱글턴
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 12주차 Session 1 (이론, 2시간): 생성 패턴

[교재 안내](../../TEXTBOOKS.md) · [Session 2 (실습)](session2_lab.md) · [이전: 11주차](../week11/session1_theory.md) · [다음: 13주차](../week13/session1_theory.md)

## 이 세션에서 배우는 것

11주차에 "의존은 약속에 두고, 실제 객체는 바깥에서 받는다"고 했다. 그러면 실제 객체는 누가, 어디서 만드는가? 생성 패턴은 이 질문에 답한다. 이번 주부터 15주차까지는 디자인 패턴을 다룬다.

- 디자인 패턴이 무엇이고 어떻게 읽는지 안다
- 여러 곳에 흩어진 생성 코드를 팩토리 함수와 등록부로 모은다(간단한 팩토리, 팩토리 메서드)
- 함께 써야 하는 객체들을 추상 팩토리로 한 벌씩 만든다
- 인자가 많은 생성자를 키워드 전용 인자와 빌더로 고친다
- 싱글턴이 테스트와 변경을 어떻게 어렵게 하는지 알고, 주입으로 바꾼다

## 교재 범위

| 책 | 범위 | 이 세션에서 쓰는 내용 |
|---|---|---|
| HFDP (Head First Design Patterns 2판) | 4장 | 간단한 팩토리, 팩토리 메서드, 추상 팩토리 |
| HFDP | 5장 | 싱글턴, 멀티스레드 문제 |
| HFDP | 부록 | 빌더 |
| FP (Fluent Python 2판) | 10장 | 일급 함수와 디자인 패턴, 등록 데코레이터 |
| CC (Code Complete 2판) | 7.5 | 매개변수의 개수와 순서 |

HFDP의 예제는 Java다. 수업에서는 같은 생각을 Python으로 옮기고, Python에서 더 간단해지는 부분을 따로 짚는다. 빌더는 HFDP 부록에서 짧게만 다루므로 12.4는 이 강의 노트를 주교재로 삼는다.

## 시간 배분 (100분)

| 구간 | 내용 | 시간 |
|---|---|---|
| 12.1 | 디자인 패턴 읽는 법 | 15분 |
| 12.2 | 팩토리: 만드는 코드를 한곳에 | 25분 |
| 12.3 | 추상 팩토리: 어울리는 객체를 한 벌로 | 15분 |
| (쉬는 시간) | | |
| 12.4 | 빌더: 복잡한 객체를 단계별로 | 20분 |
| 12.5 | 싱글턴과 그 대가 | 25분 |

## 이 세션의 공통 예제

성적 보고서 프로그램이다. 성적 목록을 여러 형식으로 내보내고, 양식에 맞춰 문서를 만들고, 표시 방법을 설정하고, 발행할 때 번호를 붙인다. 네 군데에 문제가 있다.

```python
# 1. 형식을 묻는 if 문이 여러 함수에 흩어져 있다
def export(rows, fmt):
    if fmt == "csv": ...
    elif fmt == "json": ...
    elif fmt == "md": ...

def extension_for(fmt):
    if fmt == "csv": return ".csv"
    elif fmt == "json": return ".json"
    elif fmt == "md": return ".md"

# 2. 문서의 부분마다 양식을 따로 고른다. 꼬리말은 양식을 묻지도 않는다
def render_document(style, title, rows, author):
    if style == "markdown": ...  # 제목
    else: ...
    if style == "markdown": ...  # 표
    else: ...
    parts.append(f"> 작성: {author}")  # 꼬리말

# 3. 인자 일곱 개를 순서대로 넘긴다
Report("2026-1 프로그래밍 방법론", SAMPLE_ROWS, "홍길동", "score", False, 3, True)

# 4. 번호기는 프로그램 전체에 하나뿐이다
def issue(title):
    number = ReportNumberer.instance().next_number()
    return f"{number} {title}"
```

| 문제 | 증상 | 패턴 | 구간 |
|---|---|---|---|
| 1 | 형식 하나를 더하려면 if 문을 모두 찾아 고쳐야 한다 | 팩토리 | 12.2 |
| 2 | HTML 문서에 마크다운 꼬리말이 섞인다 | 추상 팩토리 | 12.3 |
| 3 | 의도와 다른 보고서가 나오는데 오류가 나지 않는다 | 빌더(와 키워드 인자) | 12.4 |
| 4 | 테스트가 혼자 돌리면 통과하고 같이 돌리면 실패한다 | 싱글턴의 문제 | 12.5 |

---

## 12.1 디자인 패턴 읽는 법 (15분)

**핵심 질문**: 패턴은 외워서 그대로 찍어 내는 설계도인가?

### 패턴이란

디자인 패턴은 **어떤 맥락에서 되풀이되는 문제와 그 해법의 핵심**을 이름 붙여 기록한 것이다. 건축가 크리스토퍼 알렉산더의 "패턴 언어"에서 시작했고, 1994년 감마, 헬름, 존슨, 블리시디스 네 사람(흔히 GoF, Gang of Four)의 책 *Design Patterns*가 객체지향 설계의 패턴 23개를 정리했다.

패턴 하나는 네 부분으로 읽는다.

| 부분 | 묻는 것 |
|---|---|
| 이름 | 동료에게 한 단어로 설계를 전할 수 있는가 |
| 문제 | 언제 쓰는가. 어떤 변경이나 어려움이 있을 때인가 |
| 해법 | 어떤 클래스와 객체가 어떻게 협력하는가 |
| 결과 | 무엇을 얻고 무엇을 치르는가 |

해법만 외우면 패턴을 잘못 쓴다. **문제와 결과를 함께 읽어야** 쓸 때와 쓰지 않을 때를 가린다.

### 세 가지 분류

| 분류 | 다루는 질문 | GoF 패턴 | 수업 |
|---|---|---|---|
| 생성 | 객체를 누가, 어떻게 만드는가 | 팩토리 메서드, 추상 팩토리, 빌더, 프로토타입, 싱글턴 | 12주(프로토타입 제외) |
| 구조 | 객체를 어떻게 조합하는가 | 어댑터, 브리지, 컴포지트, 데코레이터, 퍼사드, 플라이웨이트, 프록시 | 13주(어댑터, 데코레이터, 퍼사드, 컴포지트) |
| 행위 | 객체가 일을 어떻게 나누고 주고받는가 | 책임 연쇄, 커맨드, 인터프리터, 반복자, 중재자, 메멘토, 옵서버, 상태, 전략, 템플릿 메서드, 방문자 | 14주(전략, 템플릿 메서드, 상태, 옵서버, 커맨드) |

대부분의 패턴은 11주차의 원칙(개방-폐쇄, 의존성 역전, 상속보다 합성)을 구체적인 모양으로 굳힌 것이다. 패턴 이름보다 **어떤 변경을 쉽게 하려는 것인지**를 먼저 본다.

### Python에서의 패턴

GoF의 패턴은 C++와 Smalltalk를 기준으로 쓰였다. Python에서는 함수와 클래스가 값(일급 객체)이라 많은 패턴이 짧아지거나 아예 보이지 않게 된다. 피터 노빅은 1996년 발표에서 23개 중 16개가 동적 언어에서는 훨씬 단순해진다고 했다(FP 10장 도입부에서 소개한다).

| Java에서 클래스를 따로 만드는 일 | Python에서 |
|---|---|
| 객체를 만들어 주는 팩토리 클래스 | 클래스 자체가 부를 수 있는 값이다. `make = CsvExporter; make()` |
| 인자 조합마다 생성자를 따로 두거나 빌더를 만든다 | 키워드 인자와 기본값 |
| 하나뿐인 객체(싱글턴) | 모듈은 한 번만 불러와지는 하나뿐인 객체다 |

그래서 이 수업은 패턴마다 "Java식 구조"와 "Python에서 실제로 쓰는 모양"을 함께 보인다.

### 패턴을 쓰려고 문제를 찾지 않는다

패턴을 처음 배우면 모든 곳에 쓰고 싶어진다. 형식이 두 개뿐이고 늘어날 일이 없는데 팩토리와 등록부를 만들면 코드만 길어진다. 순서는 늘 **문제가 먼저**다. 실제로 겪은 변경의 어려움, 실제로 시험하기 어려운 코드가 있을 때 패턴을 꺼낸다. 15주차에 과잉 설계로 다시 다룬다.

**교재**: FP 10장 도입부. 패턴의 정의와 분류는 HFDP 13장에 있으며 15주차에 읽는다.

**확인 질문**: `make = CsvExporter`라고 쓴 뒤 `make()`를 부르면 무엇이 만들어지는가? "Python에서는 클래스 자체가 팩토리다"라는 말을 이 예로 설명하라.

---

## 12.2 팩토리: 만드는 코드를 한곳에 (25분)

**핵심 질문**: 형식 하나를 더하는데 왜 여러 함수를 고쳐야 하는가?

### 문제: 흩어진 if 문

형식을 묻는 곳마다 같은 if 사슬이 생긴다. `export`, `extension_for`, 그리고 실제 프로그램이라면 명령줄 도움말의 형식 목록, 저장 대화상자의 파일 종류까지. 형식 하나를 더하려면 이 모든 곳을 찾아 고쳐야 하고, 한 곳을 빠뜨려도 오류가 나지 않는다. 변경 하나에 여러 곳을 고쳐야 하는 이런 냄새를 "산탄총 수술"이라고 부른다(RF 3장, 15주차).

문제의 뿌리는 **무엇을 만들지 고르는 코드**와 **만든 것을 쓰는 코드**가 섞여 있다는 것이다.

### 간단한 팩토리: 고르는 곳을 한 군데로

형식마다 클래스를 하나씩 만들고, 모두 같은 약속을 지키게 한다.

```python
class Exporter(Protocol):
    extension: str

    def export(self, rows: list[Row]) -> str: ...


class CsvExporter:
    extension = ".csv"

    def export(self, rows: list[Row]) -> str:
        lines = ["name,score"] + [f"{row.name},{row.score:.1f}" for row in rows]
        return "\n".join(lines)
```

그리고 형식 이름으로 객체를 만들어 주는 함수를 하나 둔다.

```python
EXPORTERS = {"csv": CsvExporter, "json": JsonExporter, "md": MarkdownExporter}


def make_exporter(fmt: str) -> Exporter:
    try:
        exporter_class = EXPORTERS[fmt]
    except KeyError:
        available = ", ".join(sorted(EXPORTERS))
        raise ValueError(f"지원하지 않는 형식: {fmt} (가능한 형식: {available})") from None
    return exporter_class()
```

`make_exporter`처럼 조건을 받아 알맞은 객체를 만들어 주는 함수를 **간단한 팩토리**라고 한다. HFDP 4장은 이것이 엄밀히는 디자인 패턴이 아니라 자주 쓰는 관용구라고 말한다. 핵심은 **어떤 클래스를 만들지 고르는 결정이 한곳에만 있다**는 것이다. if 사슬이 있던 곳은 모두 이렇게 된다.

```python
def export(rows, fmt):
    return make_exporter(fmt).export(rows)


def extension_for(fmt):
    return make_exporter(fmt).extension
```

사전의 값이 클래스라는 점을 보라. Java라면 `new CsvExporter()`를 조건문 안에 써야 하지만, Python에서는 클래스를 사전에 넣어 두었다가 꺼내서 부를 수 있다.

### 등록 데코레이터

사전을 따로 관리하면 클래스를 만들고 사전에 넣는 것을 잊을 수 있다. FP 10장은 함수를 정의하는 바로 그 자리에서 목록에 등록하는 데코레이터를 보여 준다. 같은 생각을 클래스에 쓴다.

```python
EXPORTERS: dict[str, type[Exporter]] = {}


def register(fmt):
    def decorate(cls):
        EXPORTERS[fmt] = cls
        return cls
    return decorate


@register("tsv")
class TsvExporter:
    extension = ".tsv"

    def export(self, rows: list[Row]) -> str: ...
```

`@register("tsv")`를 붙이는 것은 클래스를 정의한 뒤 `TsvExporter = register("tsv")(TsvExporter)`를 실행하는 것과 같다. 클래스는 그대로 돌려받고, 그 사이에 등록부에 이름이 올라간다. 데코레이터는 13주차에 자세히 다룬다.

이제 새 형식은 **클래스 하나를 더하는 것으로 끝난다**. `make_exporter`, `export`, `extension_for`는 고치지 않는다. 11.2의 개방-폐쇄 원칙이다.

### 팩토리 메서드

GoF의 **팩토리 메서드** 패턴은 객체를 만드는 메서드를 상위 클래스에 두고, 어떤 클래스의 객체를 만들지는 하위 클래스가 정하게 한다. HFDP 4장의 피자 가게에서 `order_pizza`는 굽고 자르고 포장하는 절차를 정하고, 어떤 피자를 만들지는 `create_pizza`를 재정의한 뉴욕 지점과 시카고 지점이 정한다.

```python
class ReportWriter:
    def write(self, rows: list[Row], stem: str) -> Path:
        exporter = self.create_exporter()  # 팩토리 메서드
        path = Path(stem + exporter.extension)
        path.write_text(exporter.export(rows), encoding="utf-8")
        return path

    def create_exporter(self) -> Exporter:
        raise NotImplementedError


class CsvReportWriter(ReportWriter):
    def create_exporter(self) -> Exporter:
        return CsvExporter()
```

Python에서는 상속 대신 **만드는 방법 자체를 인자로 받는** 경우가 더 많다. 클래스가 곧 부를 수 있는 값이므로 그대로 넘기면 된다(10주차의 합성, 11주차의 주입).

```python
class ReportWriter:
    def __init__(self, make_exporter: Callable[[], Exporter]) -> None:
        self.make_exporter = make_exporter


writer = ReportWriter(CsvExporter)  # 클래스를 넘긴다
```

### 세 방식 비교

| 방식 | 무엇을 만들지 누가 정하는가 | 새 종류를 더할 때 |
|---|---|---|
| if 사슬 | 쓰는 곳마다 각자 | 모든 if 사슬을 찾아 고친다 |
| 간단한 팩토리와 등록부 | 팩토리 함수 한 곳 | 클래스를 더하고 등록한다 |
| 팩토리 메서드 | 하위 클래스(또는 넘겨받은 클래스) | 하위 클래스를 더한다 |

치르는 것도 있다. 어떤 클래스가 만들어지는지 알려면 등록부를 찾아봐야 하므로 코드를 따라 읽기가 한 단계 어려워진다. 등록부는 프로그램 전체가 함께 쓰는 사전이므로 12.5의 문제를 일부 가진다. 형식이 두 개뿐이고 늘어날 일이 없다면 if 문이 더 낫다.

**교재**: HFDP 4장(간단한 팩토리, 팩토리 메서드), FP 10장(등록 데코레이터)

**확인 질문**: 명령줄 도움말에 "가능한 형식: csv, json, md"를 보여 주려 한다. if 사슬일 때와 등록부가 있을 때, 형식을 하나 더하면 도움말은 각각 어떻게 되는가?

---

## 12.3 추상 팩토리: 어울리는 객체를 한 벌로 (15분)

**핵심 질문**: HTML 문서에 마크다운 꼬리말이 섞이는 결함은 어디서 왔는가?

### 문제: 부분마다 따로 고른다

`render_document`는 제목을 만들 때, 표를 만들 때 각각 양식을 묻는다. 세 번 물으면 세 번 틀릴 기회가 있다. 실제로 꼬리말은 양식을 묻지 않아서 HTML 문서에도 `> 작성: 홍길동`이 들어간다. 게다가 모르는 양식 이름(`"pdf"`)을 받으면 `else`로 빠져 아무 말 없이 HTML을 만든다(3주차의 "조용한 실패").

### 해법: 부분들을 한 벌로 만드는 공장

**추상 팩토리** 패턴은 서로 관련된 객체들의 가족을, 구체적인 클래스를 지정하지 않고 만드는 인터페이스를 둔다. HFDP 4장에서 뉴욕 지점과 시카고 지점은 각자 원재료 공장을 가진다. 뉴욕 공장은 얇은 도우와 마리나라 소스를, 시카고 공장은 두꺼운 도우와 토마토 소스를 한 벌로 준다. 피자를 만드는 코드는 어느 공장인지 모른 채 "도우를 달라", "소스를 달라"고만 한다.

성적 문서에서는 제목, 표, 꼬리말이 한 벌이다.

```python
class Part(Protocol):
    def render(self) -> str: ...


class DocumentFactory(Protocol):
    def heading(self, text: str) -> Part: ...
    def table(self, rows: list[Row]) -> Part: ...
    def footer(self, author: str) -> Part: ...


class HtmlFactory:
    def heading(self, text: str) -> Part:
        return HtmlHeading(text)

    def table(self, rows: list[Row]) -> Part:
        return HtmlTable(rows)

    def footer(self, author: str) -> Part:
        return HtmlFooter(author)


def build_document(factory: DocumentFactory, title: str, rows: list[Row], author: str) -> str:
    parts = [factory.heading(title), factory.table(rows), factory.footer(author)]
    return "\n\n".join(part.render() for part in parts)
```

| 공장 | 제목 | 표 | 꼬리말 |
|---|---|---|---|
| `MarkdownFactory` | `MarkdownHeading` | `MarkdownTable` | `MarkdownFooter` |
| `HtmlFactory` | `HtmlHeading` | `HtmlTable` | `HtmlFooter` |

가로 한 줄이 한 가족이다. 양식은 **공장을 고를 때 한 번만** 정한다. `HtmlFactory`는 HTML 부분만 돌려주므로 HTML 문서에 마크다운 꼬리말이 섞일 길이 없다. `build_document`는 양식을 묻지 않는다.

부분을 문자열이 아니라 객체로 만들면 문서를 먼저 조립해 두고 그리기는 나중에 할 수 있다. 예를 들어 부분 목록에서 제목 부분만 골라 목차를 만들 수 있다. 실습의 부분은 `render()` 하나뿐이라 문자열과 큰 차이가 없지만, 패턴의 모양을 그대로 따른다.

### 가족 추가와 부분 추가는 다르다

| 변경 | 고칠 곳 |
|---|---|
| 새 양식(예: 일반 텍스트) | 새 공장과 그 부분들을 더한다. 기존 코드는 고치지 않는다 |
| 새 부분 종류(예: 평균 줄) | 약속(`DocumentFactory`)과 **모든** 공장을 고친다 |

추상 팩토리는 가로(가족) 방향 확장에는 열려 있지만 세로(부분 종류) 방향 확장에는 닫혀 있지 않다. 11.2의 "모든 변경에 닫힐 수는 없다"의 예다. 다행히 약속에 메서드를 더하면 mypy가 그 메서드가 없는 공장을 모두 찾아 준다. 실습 2에서 확인한다.

### 팩토리 메서드와 비교

| | 팩토리 메서드 | 추상 팩토리 |
|---|---|---|
| 만드는 것 | 제품 하나 | 관련된 제품 여러 개(가족) |
| 방법 | 상속: 하위 클래스가 만드는 메서드를 재정의 | 합성: 공장 객체를 받아서 쓴다 |

HFDP 4장 끝에서 두 패턴을 이렇게 비교한다. 실제 코드에서는 둘이 함께 나온다. 공장 객체를 이름으로 고르는 `FACTORIES[style]`은 12.2의 간단한 팩토리다.

**교재**: HFDP 4장(추상 팩토리, 두 패턴의 비교)

**확인 질문**: `render_document("pdf", ...)`가 조용히 HTML을 만드는 대신 `ValueError`를 내게 하려면 공장을 고르는 코드를 어떻게 쓰면 되는가? 12.2의 `make_exporter`와 비교하라.

---

## 12.4 빌더: 복잡한 객체를 단계별로 (20분)

**핵심 질문**: `Report("…", SAMPLE_ROWS, "홍길동", "score", False, 3, True)`에서 `False`는 무엇인가?

### 문제: 위치 인자와 불리언 함정

CC 7.5는 매개변수를 일곱 개 정도까지로 제한하라고 한다. 개수보다 더 위험한 것은 비슷한 인자가 이어질 때 순서를 바꿔 써도 아무도 모른다는 점이다. 표본 보고서는 "점수 높은 순, 상위 3명, 평균은 숨김"을 의도했지만 `descending` 자리와 `show_average` 자리의 값을 바꿔 썼다. 실행하면 점수가 **낮은** 세 명과 평균이 나온다.

```
2026-1 프로그래밍 방법론 (작성: 홍길동)
최지우 66.4
이도윤 78.0
박서준 85.6
평균 80.3
```

오류가 나지 않으니 테스트가 없으면 모른다. Clean Code 3장도 불리언을 인자로 넘기는 "플래그 인수"를 피하라고 한다. 호출하는 줄만 봐서는 `True`가 무엇을 켜는지 알 수 없기 때문이다.

### Python의 첫 번째 답: 키워드 전용 인자

```python
@dataclass(frozen=True, kw_only=True)
class Report:
    title: str
    rows: tuple[Row, ...]
    author: str = "익명"
    sort_by: str = "name"
    descending: bool = False
    top: int | None = None
    show_average: bool = False

    def __post_init__(self) -> None:
        if self.sort_by not in ("name", "score"):
            raise ValueError(f"정렬 기준은 name 또는 score여야 합니다: {self.sort_by!r}")
        ...


report = Report(
    title="2026-1 프로그래밍 방법론",
    rows=tuple(SAMPLE_ROWS),
    author="홍길동",
    sort_by="score",
    descending=True,
    top=3,
)
```

| 장치 | 하는 일 |
|---|---|
| `kw_only=True` | 모든 필드를 키워드로만 받는다. 위치 인자로 부르면 `TypeError`. 함수에서는 `def f(a, *, b)`처럼 `*` 뒤의 인자가 키워드 전용이다 |
| 기본값 | 필요한 설정만 쓴다 |
| `frozen=True` | 만든 뒤에는 바꿀 수 없다(10주차) |
| `__post_init__` | 잘못된 설정은 만드는 순간 거절한다(10주차의 불변식) |

`kw_only=True`로 바꾸면 기존의 위치 인자 호출은 모두 `TypeError: Report.__init__() takes 1 positional argument but 8 were given`으로 실패하고, mypy도 `Too many positional arguments`로 그 줄을 짚는다. 고쳐야 할 호출부를 빠짐없이 찾아 주는 셈이다. Java에서 빌더를 쓰는 이유의 대부분은 Python에서는 이것으로 해결된다.

### 그래도 빌더가 필요할 때

GoF의 **빌더** 패턴은 복잡한 객체를 만드는 과정을 그 결과물과 분리한다. HFDP 부록의 예는 휴가 계획이다. 날짜마다 호텔, 공연 표, 식당 예약을 하나씩 더해 가다가 마지막에 완성된 계획을 받는다. Python에서 빌더가 여전히 쓸모 있는 때는 다음과 같다.

1. 재료가 한꺼번에 오지 않고 **차례로** 온다. 예: 파일을 한 줄씩 읽으며 성적을 더한다.
2. 재료가 **들어오는 그 자리에서** 검사해 알리고 싶다. 예: "2번째 줄의 점수가 범위를 벗어났다".
3. 완성품은 불변이어야 하지만, 만드는 동안은 계속 바뀐다.

```python
class ReportBuilder:
    def __init__(self, title: str) -> None:
        self._title = title
        self._rows: list[Row] = []
        self._sort_by = "name"
        ...

    def add_row(self, name: str, score: float) -> Self:
        if not 0 <= score <= 100:
            raise ValueError(f"점수는 0~100이어야 합니다: {name} {score}")
        if any(row.name == name for row in self._rows):
            raise ValueError(f"이름이 중복되었습니다: {name}")
        self._rows.append(Row(name, score))
        return self

    def sorted_by(self, key: str, *, descending: bool = False) -> Self:
        self._sort_by = key
        self._descending = descending
        return self

    def build(self) -> Report:
        return Report(title=self._title, rows=tuple(self._rows), sort_by=self._sort_by, ...)


report = (
    ReportBuilder("제목")
    .add_row("김하늘", 91.3)
    .add_row("이도윤", 78.0)
    .sorted_by("score", descending=True)
    .build()
)
```

설정 메서드가 자기 자신을 돌려주므로(`Self`, Python 3.11부터) 점으로 이어 부를 수 있다. 이런 모양을 유창한 인터페이스(fluent interface)라고 한다.

빌더는 표준 관용구에도 숨어 있다. 문자열은 불변이므로 조각을 많이 이어 붙일 때는 리스트에 모았다가 `"".join(parts)`로 한 번에 만든다. "바뀌는 쪽에서 모으고, 마지막에 불변 결과를 만든다"는 빌더와 같은 생각이다.

### 검사는 어디서 하는가

| 무엇을 | 어디서 | 이유 |
|---|---|---|
| 설정 값(빈 제목, 빈 목록, 정렬 기준, top) | `Report.__post_init__` | 빌더를 거치지 않고 만들 때도 지켜져야 하는 불변식이다 |
| 들어오는 재료 하나하나(점수 범위, 이름 중복) | `ReportBuilder.add_row` | 잘못된 줄을 들어온 곳에서 알린다 |

같은 검사를 두 곳에 쓰지 않는다. 빌더가 설정 값까지 검사하면 `Report`의 규칙이 바뀔 때 두 곳을 고쳐야 한다.

치르는 것: 클래스가 하나 늘고, 빌더의 필드가 완성품의 필드를 되풀이한다. 재료가 한꺼번에 있으면 키워드 인자로 충분하다.

**교재**: HFDP 부록(빌더), CC 7.5(매개변수의 개수와 순서), Clean Code 3장(플래그 인수)

**확인 질문**: 실습의 `report_from_lines`는 오류 메시지에 "2번째 줄"을 넣는다. 빌더 없이 줄을 모두 읽은 뒤 `Report(...)`를 한 번에 만들면 어느 줄이 잘못인지 알릴 수 있는가? 무엇을 더 해야 하는가?

---

## 12.5 싱글턴과 그 대가 (25분)

**핵심 질문**: 테스트를 하나씩 돌리면 통과하는데 같이 돌리면 실패하는 이유는 무엇인가?

### 의도와 구현

**싱글턴** 패턴은 클래스의 인스턴스가 하나뿐임을 보장하고, 그 인스턴스에 접근하는 전역 지점을 둔다. HFDP 5장의 예는 초콜릿 공장의 보일러다. 보일러를 제어하는 객체가 둘이 되면 이미 가득 찬 보일러에 재료를 또 붓게 된다.

```python
class ReportNumberer:
    _instance = None

    def __init__(self) -> None:
        self.last = 0

    @classmethod
    def instance(cls) -> "ReportNumberer":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def next_number(self) -> str:
        self.last += 1
        return f"R-{self.last:04d}"


def issue(title: str) -> str:
    return f"{ReportNumberer.instance().next_number()} {title}"
```

Java는 생성자를 `private`으로 막아 둘째 객체를 만들 수 없게 하지만, Python에는 그런 장치가 없어 `ReportNumberer()`로 얼마든지 새로 만들 수 있다. "하나뿐"은 모두가 `instance()`를 쓴다는 약속에 기대고 있다.

HFDP 5장은 멀티스레드 문제도 다룬다. 두 스레드가 거의 동시에 `instance()`를 부르면 둘 다 `_instance is None`을 보고 객체를 하나씩 만들 수 있다. Python도 마찬가지다. "검사하고 만들기"는 한 번에 일어나는 동작이 아니므로 `threading.Lock`으로 감싸야 한다.

### 대가

| 문제 | 설명 | 관련 |
|---|---|---|
| 숨은 의존 | `issue(title)`의 서명만 봐서는 번호기에 의존한다는 것을 알 수 없다 | 11.1 |
| 테스트 간섭 | 모든 테스트가 같은 번호기를 쓴다. 결과가 실행 순서와 앞선 테스트에 따라 바뀐다 | 4주차 |
| 바꿔 끼울 수 없다 | 테스트에서 가짜 번호기를 넣을 자리가 없다 | 11.5 |
| 요구가 바뀌면 깨진다 | "학과별로 번호를 따로 매겨 달라"는 요구를 하나뿐인 번호기로는 들어줄 수 없다 | |
| 책임이 둘이다 | 번호 매기기와 "나는 하나뿐이다"라는 자기 관리를 함께 한다 | 11.2 |

테스트 간섭은 실습 4에서 직접 본다. 두 테스트는 각각 혼자 돌리면 통과한다. 파일 순서대로 같이 돌리면 둘째 테스트가 실패한다.

```
E       AssertionError: assert ('R-0002 중간고사', 'R-0003 기말고사') == ('R-0001 중간고사', 'R-0002 기말고사')
1 failed, 1 passed
```

순서를 바꿔 돌리면 이번에는 `test_first_report_gets_number_one`이 `'R-0003 1학기 성적'`을 받아 실패한다. 실패한 테스트에는 결함이 없다. 원인은 앞서 실행된 테스트가 남긴 상태다. 9주차에 `lru_cache`의 캐시가 프로그램 전체에서 공유된다고 했는데, 같은 성질이다.

테스트마다 `ReportNumberer._instance = None`으로 되돌리는 픽스처를 쓰면 통과는 한다. 하지만 테스트가 클래스 안쪽의 이름을 알아야 하므로 11.1의 의미 결합이고, 학과별 번호 같은 요구 변경은 여전히 들어줄 수 없다.

### 대안: 하나만 만들어 넘긴다

"프로그램에 하나만 있어야 한다"는 것은 번호기 클래스가 아니라 **프로그램을 조립하는 쪽**이 정할 일이다(11.4의 "조립은 한곳에서").

```python
class ReportNumberer:
    def __init__(self, prefix: str = "R", start: int = 0) -> None:
        self.prefix = prefix
        self.last = start

    def next_number(self) -> str: ...


def issue(title: str, numberer: ReportNumberer) -> str:
    return f"{numberer.next_number()} {title}"


def main() -> None:
    numberer = ReportNumberer()  # 프로그램에 하나. 여기서만 만든다
    ...
```

테스트는 테스트마다 새 번호기를 만들므로 순서에 상관없이 같은 결과를 낸다. 학과별 번호는 번호기를 두 개 만들면 된다. 다시 시작할 때 이어서 매기려면 저장해 둔 마지막 번호를 `start`로 넘긴다.

### 싱글턴이 괜찮은 경우

- 상태가 없거나, 프로그램이 시작할 때 한 번 정해지고 바뀌지 않는 것. 예: 설정 상수, 시작할 때 채워지는 등록부(12.2의 `EXPORTERS`).
- Python이 이미 그렇게 쓰는 것. 모듈은 한 번만 불러와지는 하나뿐인 객체다. `logging.getLogger(name)`은 같은 이름이면 같은 로거를 돌려준다(6주차).

판단 기준은 하나다. **테스트가 그 상태를 바꾸거나, 그 상태에 따라 결과가 달라지는가?** 그렇다면 주입한다.

**교재**: HFDP 5장(싱글턴, 멀티스레드 문제)

**확인 질문**: 등록부 `EXPORTERS`도 프로그램 전체에 하나뿐이다. 실습 1의 테스트는 등록부에 형식을 더할 때 `monkeypatch.setitem`을 쓴다. 그냥 `EXPORTERS["txt"] = PlainTextExporter`라고 쓰면 어떤 문제가 생길 수 있는가?

---

## 정리

| 구간 | 한 문장 요약 | Session 2에서 하는 일 |
|---|---|---|
| 12.1 | 패턴은 문제, 해법, 결과를 함께 읽는다. Python에서는 많은 패턴이 짧아진다 | |
| 12.2 | 무엇을 만들지 고르는 결정을 팩토리 한 곳에 모은다. 등록부로 새 종류를 더한다 | 실습 1: 내보내기 형식 팩토리 |
| 12.3 | 함께 써야 하는 객체는 공장 하나가 한 벌로 만든다 | 실습 2: 문서 양식 공장 |
| 12.4 | 설정이 많으면 키워드 전용 인자, 재료가 차례로 오면 빌더 | 실습 3: 보고서 설정과 빌더 |
| 12.5 | 싱글턴은 숨은 전역 상태다. 하나만 만들어 주입한다 | 실습 4: 번호기 주입 |

## 읽을거리

- HFDP 4장. 이번 주 필수. 분량이 많으니 간단한 팩토리와 추상 팩토리 부분을 먼저 읽는다.
- HFDP 5장. 필수(짧다).
- HFDP 부록의 빌더. 선택.
- FP 10장. 선택. 14주차에 전략 패턴과 함께 다시 읽는다.
