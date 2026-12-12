"""실습 3: 보고서 설정과 빌더. 자료 버전: 0.3.0"""
import dataclasses

import pytest

from report_builder import Report, ReportBuilder, make_sample_report, report_from_lines
from rows import SAMPLE_ROWS, Row

ROWS = tuple(SAMPLE_ROWS)


# 1단계: 결함
def test_sample_report():
    assert make_sample_report().render() == (
        "2026-1 프로그래밍 방법론 (작성: 홍길동)\n김하늘 91.3\n박서준 85.6\n이도윤 78.0"
    )


# 2단계: 키워드로만 만들고, 바꿀 수 없고, 잘못된 설정은 만들 때 거절한다
def test_report_needs_keyword_arguments():
    with pytest.raises(TypeError):
        Report("제목", ROWS, "홍길동", "score", True, 3, False)


def test_report_defaults():
    report = Report(title="제목", rows=ROWS)
    assert (report.author, report.sort_by, report.descending, report.top, report.show_average) == (
        "익명", "name", False, None, False,
    )


def test_report_is_immutable():
    report = Report(title="제목", rows=ROWS)
    with pytest.raises(dataclasses.FrozenInstanceError):
        report.top = 1


@pytest.mark.parametrize("bad", [{"title": ""}, {"rows": ()}, {"sort_by": "age"}, {"top": 0}])
def test_report_rejects_bad_settings(bad):
    with pytest.raises(ValueError):
        Report(**{"title": "제목", "rows": ROWS, **bad})


def test_average_counts_every_student():
    report = Report(title="제목", rows=ROWS, sort_by="score", descending=True, top=1, show_average=True)
    assert report.render() == "제목 (작성: 익명)\n김하늘 91.3\n평균 80.3"


# 3단계: 빌더
def test_builder_makes_same_report_as_keywords():
    built = (
        ReportBuilder("제목")
        .add_row("김하늘", 91.3)
        .add_row("이도윤", 78.0)
        .by_author("홍길동")
        .sorted_by("score", descending=True)
        .top(1)
        .with_average()
        .build()
    )
    assert built == Report(
        title="제목",
        rows=(Row("김하늘", 91.3), Row("이도윤", 78.0)),
        author="홍길동",
        sort_by="score",
        descending=True,
        top=1,
        show_average=True,
    )


def test_builder_checks_score_when_row_is_added():
    builder = ReportBuilder("제목")
    with pytest.raises(ValueError, match="0~100"):
        builder.add_row("김하늘", 101)


def test_builder_rejects_duplicate_name():
    builder = ReportBuilder("제목").add_row("김하늘", 91.3)
    with pytest.raises(ValueError, match="중복"):
        builder.add_row("김하늘", 80)


def test_builder_leaves_setting_checks_to_report():
    builder = ReportBuilder("제목").add_row("김하늘", 91.3).sorted_by("age")
    with pytest.raises(ValueError):
        builder.build()


def test_report_from_lines_tells_which_line_is_wrong():
    with pytest.raises(ValueError, match="2번째 줄"):
        report_from_lines("제목", ["김하늘,91.3", "이도윤,178", "박서준,85.6"])
