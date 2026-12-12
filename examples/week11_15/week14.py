"""14주차: 전략, 상태 전이, Observer, 명령 취소."""
from collections.abc import Callable


def total(amount: int, discount: Callable[[int], int]) -> int:
    if amount < 0:
        raise ValueError('금액은 음수일 수 없다')
    result = discount(amount)
    if not 0 <= result <= amount:
        raise ValueError('할인 후 금액이 범위를 벗어났다')
    return result


def transition(state: str, event: str) -> str:
    rules = {('draft', 'submit'): 'submitted', ('submitted', 'approve'): 'approved'}
    try:
        return rules[state, event]
    except KeyError as exc:
        raise ValueError(f'허용되지 않은 전이: {state}, {event}') from exc


class EventBus:
    def __init__(self) -> None:
        self.listeners: list[Callable[[str], None]] = []

    def publish(self, message: str) -> None:
        for listener in self.listeners.copy():
            listener(message)


class Counter:
    def __init__(self) -> None:
        self.value = 0
        self.history: list[int] = []

    def add(self, amount: int) -> None:
        self.history.append(self.value)
        self.value += amount

    def undo(self) -> None:
        if not self.history:
            raise ValueError('되돌릴 명령이 없다')
        self.value = self.history.pop()
