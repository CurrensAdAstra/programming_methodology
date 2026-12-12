"""일정 - 13주차 실습 공용.

자료 버전: 0.3.0
"""
from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class Event:
    day: date
    start: time
    title: str


class Calendar:
    """일정 목록. 날짜로 찾는다."""

    def __init__(self, events: list[Event]) -> None:
        self.events = list(events)

    def events_on(self, day: date) -> list[Event]:
        """day의 일정을 시작 시각 순서로 돌려준다."""
        return sorted((event for event in self.events if event.day == day), key=lambda event: event.start)


SAMPLE_EVENTS = [
    Event(date(2026, 3, 2), time(14, 0), "팀 회의"),
    Event(date(2026, 3, 2), time(9, 0), "프로그래밍 방법론"),
    Event(date(2026, 3, 3), time(10, 30), "도서관 반납"),
]
