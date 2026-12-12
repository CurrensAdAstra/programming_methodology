"""날씨 제공자 꾸미기 - 13주차 실습 2 예시 풀이.

자료 버전: 0.3.0

LoggingProvider와 CachingProvider는 다른 WeatherProvider를 감싸 기능을 더하는 객체다(데코레이터 패턴).
감싼 객체와 같은 약속(current)을 지키므로 몇 겹이든 감쌀 수 있고, 쓰는 쪽은 감싸였는지 알 필요가 없다.
retry는 함수에 붙이는 Python 데코레이터다.
"""
import functools
import logging
from collections.abc import Callable
from typing import ParamSpec, TypeVar

from weather import Weather, WeatherProvider

logger = logging.getLogger(__name__)


class LoggingProvider:
    """요청과 결과를 기록한다."""

    def __init__(self, inner: WeatherProvider) -> None:
        self.inner = inner

    def current(self, city: str) -> Weather:
        logger.info("날씨 요청: %s", city)
        weather = self.inner.current(city)
        logger.info("날씨 응답: %s %.1f도", city, weather.temperature_c)
        return weather


class CachingProvider:
    """같은 도시의 결과를 ttl_seconds초 동안 다시 쓴다.

    clock은 초 단위의 현재 시각을 돌려주는 함수다. 실제로는 time.monotonic을, 테스트에서는 가짜 시계를 넘긴다.
    가져온 지 ttl_seconds초가 지나지 않은 결과가 있으면 inner를 부르지 않고 그 결과를 돌려준다.
    """

    def __init__(self, inner: WeatherProvider, clock: Callable[[], float], ttl_seconds: float = 600) -> None:
        self.inner = inner
        self.clock = clock
        self.ttl_seconds = ttl_seconds
        self._cache: dict[str, tuple[float, Weather]] = {}  # 도시 -> (가져온 시각, 날씨)

    def current(self, city: str) -> Weather:
        now = self.clock()
        cached = self._cache.get(city)
        if cached is not None:
            fetched_at, weather = cached
            if now - fetched_at < self.ttl_seconds:
                return weather
        weather = self.inner.current(city)
        self._cache[city] = (now, weather)
        return weather


P = ParamSpec("P")
R = TypeVar("R")


def retry(
    times: int, exceptions: tuple[type[Exception], ...] = (ConnectionError,)
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """함수가 exceptions 중 하나를 내면 다시 부르는 데코레이터를 만든다. 모두 times번까지 시도한다.

    마지막 시도에서도 실패하면 그 예외를 그대로 내보낸다. exceptions에 없는 예외는 다시 시도하지 않는다.
    실패할 때마다 경고를 하나 기록한다. 감싼 함수의 이름과 docstring은 그대로 유지한다.
    """
    if times < 1:
        raise ValueError(f"times는 1 이상이어야 합니다: {times}")

    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, times):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    logger.warning("%s 실패(%d/%d): %s", func.__qualname__, attempt, times, error)
            return func(*args, **kwargs)  # 마지막 시도. 실패하면 예외가 그대로 나간다

        return wrapper

    return decorate
