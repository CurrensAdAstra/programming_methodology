"""실습 4: 번호기를 주입받는 새 설계. 자료 버전: 0.3.0"""
from numbering import ReportNumberer, issue


def test_first_report_gets_number_one():
    assert issue("1학기 성적", ReportNumberer()) == "R-0001 1학기 성적"


def test_numbers_increase_one_by_one():
    numberer = ReportNumberer()
    assert issue("중간고사", numberer) == "R-0001 중간고사"
    assert issue("기말고사", numberer) == "R-0002 기말고사"


def test_departments_have_separate_numbers():
    cs, ee = ReportNumberer("CS"), ReportNumberer("EE")
    assert [issue("a", cs), issue("b", ee), issue("c", cs)] == ["CS-0001 a", "EE-0001 b", "CS-0002 c"]


def test_numbering_can_resume_after_restart():
    assert ReportNumberer(start=41).next_number() == "R-0042"
