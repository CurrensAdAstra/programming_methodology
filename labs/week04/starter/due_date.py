"""도서 반납 예정일 - 4주차 실습 4(TDD). 자료 버전: 0.3.0

규칙
- 반납 예정일은 대출일로부터 대출 기간(일)만큼 지난 날이다.
- 그날이 토요일, 일요일, 또는 휴관일이면 그다음 첫 개관일로 미룬다.
- 대출 기간이 1일 미만이면 ValueError를 낸다.

이 파일은 비어 있다. test_due_date.py에 테스트를 하나씩 쓰면서 채운다.
"""
from datetime import date


def due_date(borrowed_on: date, loan_days: int, closed_days: set[date]) -> date:
    """반납 예정일. closed_days는 주말 외의 휴관일(공휴일 등)이다."""
    raise NotImplementedError
