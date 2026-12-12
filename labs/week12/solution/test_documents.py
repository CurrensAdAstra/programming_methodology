"""실습 2: 문서 양식 가족(추상 팩토리). 자료 버전: 0.3.0"""
import pytest

from documents import HtmlFactory, MarkdownFactory, build_document, render_document
from rows import Row

TWO_ROWS = [Row("김하늘", 91.3), Row("이도윤", 78.0)]

MARKDOWN = """# 성적표

| 이름 | 점수 |
|---|---|
| 김하늘 | 91.3 |
| 이도윤 | 78.0 |

> 작성: 홍길동"""

HTML = """<h1>성적표</h1>

<table>
<tr><th>이름</th><th>점수</th></tr>
<tr><td>김하늘</td><td>91.3</td></tr>
<tr><td>이도윤</td><td>78.0</td></tr>
</table>

<p>작성: 홍길동</p>"""


def test_markdown_document():
    assert render_document("markdown", "성적표", TWO_ROWS, "홍길동") == MARKDOWN


def test_html_document():
    assert render_document("html", "성적표", TWO_ROWS, "홍길동") == HTML


def test_unknown_style_is_rejected():
    with pytest.raises(ValueError, match="지원하지 않는 양식"):
        render_document("pdf", "성적표", TWO_ROWS, "홍길동")


def test_build_document_uses_only_the_factory():
    assert build_document(MarkdownFactory(), "성적표", TWO_ROWS, "홍길동") == MARKDOWN


def parts_of(factory):
    return [factory.heading("성적표"), factory.table(TWO_ROWS), factory.footer("홍길동")]


def test_markdown_family_has_no_html():
    assert not any("<" in part.render() for part in parts_of(MarkdownFactory()))


def test_html_family_is_all_html():
    assert all(part.render().startswith("<") for part in parts_of(HtmlFactory()))


def test_html_escapes_special_characters():
    factory = HtmlFactory()
    assert "<td>&lt;b&gt;</td>" in factory.table([Row("<b>", 1.0)]).render()
    assert factory.footer("A&B").render() == "<p>작성: A&amp;B</p>"
