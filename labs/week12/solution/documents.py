"""성적 문서 만들기 - 12주차 실습 2 예시 풀이.

자료 버전: 0.3.0

부분(제목, 표, 꼬리말)마다 양식별 클래스가 있고, 한 양식의 부분들을 한 벌로 만들어 주는
공장(추상 팩토리)이 있다. 양식은 공장을 고를 때 한 번만 정하므로 부분끼리 양식이 섞일 수 없다.
"""
from collections.abc import Callable
from dataclasses import dataclass
from html import escape
from typing import Protocol

from rows import Row


def render_document(style: str, title: str, rows: list[Row], author: str) -> str:
    """style("markdown" 또는 "html") 양식의 문서를 만든다. 모르는 양식이면 ValueError."""
    try:
        make_factory = FACTORIES[style]
    except KeyError:
        available = ", ".join(sorted(FACTORIES))
        raise ValueError(f"지원하지 않는 양식: {style} (가능한 양식: {available})") from None
    return build_document(make_factory(), title, rows, author)


class Part(Protocol):
    """문서의 한 부분(제품). 자기 모습을 문자열로 그린다."""

    def render(self) -> str: ...


class DocumentFactory(Protocol):
    """한 양식의 부분들을 한 벌로 만드는 공장(추상 팩토리)."""

    def heading(self, text: str) -> Part: ...

    def table(self, rows: list[Row]) -> Part: ...

    def footer(self, author: str) -> Part: ...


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


@dataclass(frozen=True)
class HtmlFooter:
    """[실습 2] HTML 꼬리말. 작성자 이름도 이스케이프한다."""

    author: str

    def render(self) -> str:
        return f"<p>작성: {escape(self.author)}</p>"


class HtmlFactory:
    """[실습 2] HTML 부분만 만든다. 마크다운 부분을 돌려줄 방법이 없다."""

    def heading(self, text: str) -> Part:
        return HtmlHeading(text)

    def table(self, rows: list[Row]) -> Part:
        return HtmlTable(rows)

    def footer(self, author: str) -> Part:
        return HtmlFooter(author)


FACTORIES: dict[str, Callable[[], DocumentFactory]] = {
    "markdown": MarkdownFactory,
    "html": HtmlFactory,
}


def build_document(factory: DocumentFactory, title: str, rows: list[Row], author: str) -> str:
    """공장이 만든 부분들로 문서를 만든다. 부분 사이에는 빈 줄을 하나 둔다.

    이 함수는 어떤 양식인지 묻지 않는다. 공장이 주는 부분만 쓴다.
    """
    parts = [factory.heading(title), factory.table(rows), factory.footer(author)]
    return "\n\n".join(part.render() for part in parts)
