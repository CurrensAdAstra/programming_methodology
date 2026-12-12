"""알림 발송 - 13주차 실습 3 예시 풀이.

자료 버전: 0.3.0

EmailNotifier와 SmsNotifier는 한 사람에게 보낸다(잎). 실제로 보내는 대신 보낸 메시지를 기록한다.
NotifierGroup은 여러 발송기를 하나의 발송기처럼 다룬다(컴포지트). 그룹 안에 그룹을 넣을 수 있다.
"""
from collections.abc import Iterable
from typing import Protocol


class Notifier(Protocol):
    def send(self, message: str) -> None:
        """메시지를 보낸다."""
        ...

    def count(self) -> int:
        """메시지를 받는 사람(잎)의 수."""
        ...


class EmailNotifier:
    def __init__(self, address: str) -> None:
        self.address = address
        self.sent: list[str] = []

    def send(self, message: str) -> None:
        self.sent.append(message)

    def count(self) -> int:
        return 1


class SmsNotifier:
    """문자는 짧아야 하므로 첫 줄만 보낸다."""

    def __init__(self, phone: str) -> None:
        self.phone = phone
        self.sent: list[str] = []

    def send(self, message: str) -> None:
        self.sent.append(message.split("\n", 1)[0])

    def count(self) -> int:
        return 1


class NotifierGroup:
    """여러 발송기를 하나의 발송기처럼 다룬다. 구성원으로 잎과 그룹이 모두 올 수 있다."""

    def __init__(self, name: str, members: Iterable[Notifier] = ()) -> None:
        self.name = name
        self.members: list[Notifier] = list(members)

    def add(self, member: Notifier) -> None:
        self.members.append(member)

    def send(self, message: str) -> None:
        for member in self.members:
            member.send(message)  # 구성원이 그룹이면 그 그룹이 다시 자기 구성원에게 보낸다

    def count(self) -> int:
        return sum(member.count() for member in self.members)
