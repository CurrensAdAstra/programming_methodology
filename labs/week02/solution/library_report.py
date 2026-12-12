"""도서관 연체 보고서 - 2주차 실습 예시 풀이(실행 진입점).

자료 버전: 0.3.0
실행: python library_report.py loans.csv members.csv 2026-03-31

이 파일은 명령행 인자를 읽고, 자료를 불러와, 보고서를 출력하는 일만 한다.
자료 읽기는 records.py, 대출·연체료 규칙은 rules.py, 보고서 만들기는 report.py에 있다.
"""
import sys
from datetime import date

from records import load_loans, load_members
from report import format_report


def main(argv: list[str]) -> None:
    """argv: [대출 CSV 경로, 회원 CSV 경로, 기준일(YYYY-MM-DD)]"""
    loans_path, members_path, today_text = argv
    loans = load_loans(loans_path)
    members = load_members(members_path)
    print(format_report(loans, members, date.fromisoformat(today_text)))


if __name__ == "__main__":
    main(sys.argv[1:])
