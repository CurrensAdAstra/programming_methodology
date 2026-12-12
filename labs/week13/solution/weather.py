"""날씨 - 13주차 실습 공용.

자료 버전: 0.3.0

우리 프로그램이 쓰는 날씨의 모양과 약속이다. 날씨 서비스가 무엇이든 이 모양으로 받는다.
"""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Weather:
    city: str  # 우리 쪽 도시 이름. 예: "서울"
    temperature_c: float  # 섭씨, 소수 첫째 자리까지
    humidity: int  # 퍼센트


class UnknownCityError(LookupError):
    """날씨를 알 수 없는 도시."""


class WeatherProvider(Protocol):
    def current(self, city: str) -> Weather:
        """city의 현재 날씨. 모르는 도시면 UnknownCityError, 연결에 실패하면 ConnectionError."""
        ...
