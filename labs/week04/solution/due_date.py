"""도서 반납 예정일 - 4주차 실습 4(TDD) 예시 풀이. 자료 버전: 0.3.0

규칙
- 반납 예정일은 대출일로부터 대출 기간(일)만큼 지난 날이다.
- 그날이 토요일, 일요일, 또는 휴관일이면 그다음 첫 개관일로 미룬다.
- 대출 기간이 1일 미만이면 ValueError를 낸다.
"""
from datetime import date, timedelta

SATURDAY = 5  # date.weekday()는 월요일이 0, 일요일이 6이다
ONE_DAY = timedelta(days=1)


def is_open(day: date, closed_days: set[date]) -> bool:
    """도서관이 여는 날인가. 주말과 휴관일에는 닫는다."""
    return day.weekday() < SATURDAY and day not in closed_days


def due_date(borrowed_on: date, loan_days: int, closed_days: set[date]) -> date:
    """반납 예정일. closed_days는 주말 외의 휴관일(공휴일 등)이다."""
    if loan_days < 1:
        raise ValueError(f"대출 기간은 1일 이상이어야 한다: {loan_days}")
    day = borrowed_on + timedelta(days=loan_days)
    while not is_open(day, closed_days):
        day += ONE_DAY
    return day
