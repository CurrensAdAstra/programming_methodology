"""실습 1: 내보내기 형식과 팩토리. 자료 버전: 0.3.0"""
import pytest

from exporters import EXPORTERS, export, extension_for, make_exporter
from rows import Row

TWO_ROWS = [Row("김하늘", 91.3), Row("이도윤", 78.0)]

EXPECTED = {
    "csv": "name,score\n김하늘,91.3\n이도윤,78.0",
    "json": '[{"name": "김하늘", "score": 91.3}, {"name": "이도윤", "score": 78.0}]',
    "md": "| 이름 | 점수 |\n|---|---|\n| 김하늘 | 91.3 |\n| 이도윤 | 78.0 |",
}
EXTENSIONS = {"csv": ".csv", "json": ".json", "md": ".md"}
TSV = "name\tscore\n김하늘\t91.3\n이도윤\t78.0"


# 지금 동작을 고정하는 테스트. 처음부터 통과하고, 고친 뒤에도 통과해야 한다.
@pytest.mark.parametrize("fmt", ["csv", "json", "md"])
def test_export_keeps_current_output(fmt):
    assert export(TWO_ROWS, fmt) == EXPECTED[fmt]


@pytest.mark.parametrize("fmt", ["csv", "json", "md"])
def test_extension_for_keeps_current_result(fmt):
    assert extension_for(fmt) == EXTENSIONS[fmt]


def test_unknown_format_is_rejected():
    with pytest.raises(ValueError, match="지원하지 않는 형식"):
        export(TWO_ROWS, "pdf")


# 2단계: 팩토리
@pytest.mark.parametrize("fmt", ["csv", "json", "md"])
def test_factory_makes_exporter_with_same_output(fmt):
    exporter = make_exporter(fmt)
    assert exporter.export(TWO_ROWS) == EXPECTED[fmt]
    assert exporter.extension == EXTENSIONS[fmt]


def test_factory_lists_available_formats():
    with pytest.raises(ValueError, match="가능한 형식: csv, json, md"):
        make_exporter("pdf")


class PlainTextExporter:
    """exporters.py를 고치지 않고 바깥에서 더한 형식."""

    extension = ".txt"

    def export(self, rows):
        return "\n".join(f"{row.name}: {row.score:.1f}점" for row in rows)


def test_format_added_from_outside(monkeypatch):
    # setitem으로 넣은 항목은 테스트가 끝나면 되돌려진다. 다른 테스트에 남지 않는다.
    monkeypatch.setitem(EXPORTERS, "txt", PlainTextExporter)
    assert make_exporter("txt").export(TWO_ROWS) == "김하늘: 91.3점\n이도윤: 78.0점"


# 3단계: 새 형식
def test_tsv_format():
    exporter = make_exporter("tsv")
    assert exporter.export(TWO_ROWS) == TSV
    assert exporter.extension == ".tsv"


# 4단계: 기존 함수가 팩토리를 쓰게 바꾸면 새 형식도 저절로 지원한다
def test_old_functions_know_new_format():
    assert export(TWO_ROWS, "tsv") == TSV
    assert extension_for("tsv") == ".tsv"
