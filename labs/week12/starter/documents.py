"""성적 문서 만들기 - 12주차 실습 2용 시작 코드.

자료 버전: 0.3.0

문서는 제목, 성적 표, 꼬리말(작성자) 세 부분이다. 마크다운과 HTML 두 양식을 지원한다.

위쪽의 render_document는 지금 쓰는 함수다. 부분마다 양식을 묻는 if 문이 있고,
그중 한 곳에서 양식이 섞인다. 모르는 양식 이름을 받으면 조용히 HTML로 만든다.

아래쪽은 새 설계의 뼈대다. 부분(제목, 표, 꼬리말)마다 양식별 클래스가 있고,
한 양식의 부분들을 한 벌로 만들어 주는 공장(추상 팩토리)이 있다.
실습 2에서 HTML 양식의 빈 곳을 채우고, render_document가 공장을 쓰게 바꾼다.
"""
from collections.abc import Callable
from dataclasses import dataclass
from html import escape
from typing import Protocol

from rows import Row


# ---------------------------------------------------------------------------
# 지금 쓰는 함수. 실습 2에서 공장을 쓰도록 바꾼다.
# ---------------------------------------------------------------------------
def render_document(style: str, title: str, rows: list[Row], author: str) -> str:
    """style("markdown" 또는 "html") 양식의 문서를 만든다."""
    parts = []
    if style == "markdown":
        parts.append(f"# {title}")
    else:
        parts.append(f"<h1>{escape(title)}</h1>")

    if style == "markdown":
        table = ["| 이름 | 점수 |", "|---|---|"] + [f"| {row.name} | {row.score:.1f} |" for row in rows]
        parts.append("\n".join(table))
    else:
        table = ["<table>", "<tr><th>이름</th><th>점수</th></tr>"]
        table += [f"<tr><td>{escape(row.name)}</td><td>{row.score:.1f}</td></tr>" for row in rows]
        table.append("</table>")
        parts.append("\n".join(table))

    parts.append(f"> 작성: {author}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# 새 설계. 실습 2에서 채운다.
# ---------------------------------------------------------------------------
class Part(Protocol):
    """문서의 한 부분(제품). 자기 모습을 문자열로 그린다."""

    def render(self) -> str: ...


class DocumentFactory(Protocol):
    """한 양식의 부분들을 한 벌로 만드는 공장(추상 팩토리)."""

    def heading(self, text: str) -> Part: ...

    def table(self, rows: list[Row]) -> Part: ...

    def footer(self, author: str) -> Part: ...


# 마크다운 양식: 부분 세 개와 공장. 모두 채워 두었다.
@dataclass(frozen=True)
class MarkdownHeading:
    text: str

    def render(self) -> str:
        return f"# {self.text}"


@dataclass(frozen=True)
class MarkdownTable:
    rows: list[Row]

    def render(self) -> str:
        lines = ["| 이름 | 점수 |", "|---|---|"]
        lines += [f"| {row.name} | {row.score:.1f} |" for row in self.rows]
        return "\n".join(lines)


@dataclass(frozen=True)
class MarkdownFooter:
    author: str

    def render(self) -> str:
        return f"> 작성: {self.author}"


class MarkdownFactory:
    def heading(self, text: str) -> Part:
        return MarkdownHeading(text)

    def table(self, rows: list[Row]) -> Part:
        return MarkdownTable(rows)

    def footer(self, author: str) -> Part:
        return MarkdownFooter(author)


# HTML 양식: 제목과 표는 채워 두었다. 꼬리말과 공장은 실습 2에서 만든다.
@dataclass(frozen=True)
class HtmlHeading:
    text: str

    def render(self) -> str:
        return f"<h1>{escape(self.text)}</h1>"


@dataclass(frozen=True)
class HtmlTable:
    rows: list[Row]

    def render(self) -> str:
        lines = ["<table>", "<tr><th>이름</th><th>점수</th></tr>"]
        lines += [f"<tr><td>{escape(row.name)}</td><td>{row.score:.1f}</td></tr>" for row in self.rows]
        lines.append("</table>")
        return "\n".join(lines)


# 실습 2의 1단계: 여기에 HtmlFooter를 만든다. 모양은 <p>작성: 홍길동</p>


class HtmlFactory:
    def heading(self, text: str) -> Part:
        raise NotImplementedError("실습 2")

    def table(self, rows: list[Row]) -> Part:
        raise NotImplementedError("실습 2")

    def footer(self, author: str) -> Part:
        raise NotImplementedError("실습 2")


FACTORIES: dict[str, Callable[[], DocumentFactory]] = {
    "markdown": MarkdownFactory,
    "html": HtmlFactory,
}


def build_document(factory: DocumentFactory, title: str, rows: list[Row], author: str) -> str:
    """공장이 만든 부분들로 문서를 만든다. 부분 사이에는 빈 줄을 하나 둔다.

    이 함수는 어떤 양식인지 묻지 않는다. 공장이 주는 부분만 쓴다.
    """
    raise NotImplementedError("실습 2")
