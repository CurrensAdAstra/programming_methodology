"""대출 기간과 연체료 규칙. 규칙이 바뀌면 이 파일만 고친다. 자료 버전: 0.3.0"""
from datetime import date

from records import Loan, Member

LOAN_PERIOD_DAYS = {"student": 14, "staff": 30}  # 회원 종류별 대출 기간(일)
FINE_PER_DAY = 100  # 원
MAX_FINE = 5_000  # 원
FINE_EXEMPT_KINDS = {"staff"}  # 연체료를 내지 않는 회원 종류


def overdue_days(loan: Loan, member: Member, today: date) -> int:
    """대출 기간을 넘긴 날수. 미반납이면 today까지 센다. 늦지 않았으면 0이다."""
    end_on = loan.returned_on if loan.returned_on is not None else today
    days_kept = (end_on - loan.borrowed_on).days
    return max(0, days_kept - LOAN_PERIOD_DAYS[member.kind])


def fine_for(member: Member, overdue: int) -> int:
    """연체료(원). 면제 대상이면 0원, 아니면 하루 FINE_PER_DAY원이고 MAX_FINE원을 넘지 않는다."""
    if member.kind in FINE_EXEMPT_KINDS:
        return 0
    return min(overdue * FINE_PER_DAY, MAX_FINE)
