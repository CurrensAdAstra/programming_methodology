"""실습 4의 1단계: 싱글턴 번호기의 테스트. 자료 버전: 0.3.0

폴더 전체를 테스트할 때 섞이지 않도록 이름을 test_로 시작하지 않게 했다.
파일 이름을 직접 주어 실행한다:  python -m pytest -q singleton_check.py
번호기를 주입하도록 바꾼 뒤에는 이 파일이 더 이상 맞지 않는다.
"""
from numbering import issue


def test_first_report_gets_number_one():
    assert issue("1학기 성적") == "R-0001 1학기 성적"


def test_numbers_increase_one_by_one():
    first = issue("중간고사")
    second = issue("기말고사")
    assert (first, second) == ("R-0001 중간고사", "R-0002 기말고사")
