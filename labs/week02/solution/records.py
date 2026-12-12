"""회원과 대출 기록을 CSV에서 읽어 객체로 만든다. 자료 버전: 0.3.0"""
import csv
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Member:
    """도서관 회원."""

    member_id: str
    name: str
    kind: str  # "student" 또는 "staff"


@dataclass(frozen=True)
class Loan:
    """대출 한 건. 아직 반납하지 않았으면 returned_on이 None이다."""

    member_id: str
    title: str
    borrowed_on: date
    returned_on: date | None


def load_members(path: str) -> dict[str, Member]:
    """회원 CSV(id,name,type)를 읽어 회원 번호로 찾을 수 있는 사전을 만든다."""
    with open(path, encoding="utf-8", newline="") as file:
        return {row["id"]: Member(row["id"], row["name"], row["type"]) for row in csv.DictReader(file)}


def load_loans(path: str) -> list[Loan]:
    """대출 CSV(member,title,borrowed,returned)를 읽는다. 반납일 칸이 비어 있으면 미반납이다."""
    with open(path, encoding="utf-8", newline="") as file:
        return [
            Loan(
                member_id=row["member"],
                title=row["title"],
                borrowed_on=date.fromisoformat(row["borrowed"]),
                returned_on=date.fromisoformat(row["returned"]) if row["returned"] else None,
            )
            for row in csv.DictReader(file)
        ]
