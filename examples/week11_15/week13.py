"""13주차: 외부 형식 어댑터와 캐시 데코레이터."""
from collections.abc import Callable
from functools import wraps


def adapt_temperature(raw: dict[str, float]) -> float:
    """외부 Fahrenheit 값을 내부 Celsius 계약으로 변환한다."""
    try:
        fahrenheit = raw['fahrenheit']
    except KeyError as exc:
        raise ValueError('fahrenheit 필드 누락') from exc
    return (fahrenheit - 32) * 5 / 9


def cache_one_arg(fn: Callable[[int], int]) -> Callable[[int], int]:
    cache: dict[int, int] = {}

    @wraps(fn)
    def wrapper(value: int) -> int:
        if value not in cache:
            cache[value] = fn(value)
        return cache[value]
    return wrapper
