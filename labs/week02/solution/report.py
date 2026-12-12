"""보고서에 들어갈 값을 계산하고 문자열로 만든다. 화면에 출력하지는 않는다. 자료 버전: 0.3.0"""
from dataclasses import dataclass
from datetime import date

from records import Loan, Member
from rules import fine_for, overdue_days

TOP_COUNT = 3  # "가장 오래 연체된 대출" 목록의 길이


@dataclass(frozen=True)
class OverdueItem:
    """연체된 대출 한 건을 보고서에 싣기 위한 요약."""

    member_name: str
    title: str
    days: int


def fines_by_member(loans: list[Loan], members: dict[str, Member], today: date) -> dict[str, int]:
    """회원 번호별 연체료 합계(원)."""
    fines: dict[str, int] = {}
    for loan in loans:
        member = members[loan.member_id]
        fine = fine_for(member, overdue_days(loan, member, today))
        fines[loan.member_id] = fines.get(loan.member_id, 0) + fine
    return fines


def overdue_list(loans: list[Loan], members: dict[str, Member], today: date) -> list[OverdueItem]:
    """연체된 대출만 골라 요약한다. 순서는 입력 순서 그대로다."""
    items = []
    for loan in loans:
        member = members[loan.member_id]
        days = overdue_days(loan, member, today)
        if days > 0:
            items.append(OverdueItem(member.name, loan.title, days))
    return items


def longest_overdue(items: list[OverdueItem], count: int) -> list[OverdueItem]:
    """연체 일수가 긴 순서로 count개."""
    return sorted(items, key=lambda item: item.days, reverse=True)[:count]


def format_report(loans: list[Loan], members: dict[str, Member], today: date) -> str:
    """보고서 전체를 여러 줄 문자열로 만든다."""
    items = overdue_list(loans, members, today)
    fines = fines_by_member(loans, members, today)
    lines = [
        f"도서관 연체 보고서 ({today.isoformat()} 기준)",
        "=" * 30,
        f"대출 {len(loans)}건 중 연체 {len(items)}건",
        "",
        "[회원별 연체료]",
    ]
    for member_id in sorted(fines):
        if fines[member_id] > 0:
            lines.append(f"  {members[member_id].name}: {fines[member_id]:,}원")
    lines.append(f"  합계: {sum(fines.values()):,}원")
    lines += ["", f"[가장 오래 연체된 대출 {TOP_COUNT}건]"]
    for rank, item in enumerate(longest_overdue(items, TOP_COUNT), 1):
        lines.append(f"  {rank}. {item.member_name} - {item.title} ({item.days}일)")
    lines += ["", "[미반납 도서]"]
    for loan in loans:
        if loan.returned_on is None:
            name = members[loan.member_id].name
            lines.append(f"  {name} - {loan.title} (대출일 {loan.borrowed_on.isoformat()})")
    return "\n".join(lines)
