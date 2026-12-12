"""해외 날씨 서비스 클라이언트를 흉내 낸 모듈 - 13주차 실습.

자료 버전: 0.3.0

외부 라이브러리라고 가정한다. 고치지 않는다.
- 도시를 영문 이름으로 묻는다.
- 결과는 OwmResponse 객체다. 기온은 켈빈(K), 습도는 퍼센트 정수다.
- 모르는 도시를 물으면 이 라이브러리의 예외인 OwmError를 낸다.
"""
from dataclasses import dataclass


class OwmError(Exception):
    """이 서비스가 내는 예외."""


@dataclass(frozen=True)
class OwmResponse:
    name: str
    main_temp: float  # 켈빈
    main_humidity: int  # 퍼센트


_DATA = {
    "Seoul": (291.75, 61),
    "Busan": (294.35, 70),
    "Tokyo": (293.15, 65),
}


class OwmClient:
    def fetch(self, q: str) -> OwmResponse:
        try:
            temp, humidity = _DATA[q]
        except KeyError:
            raise OwmError(f"city not found: {q}") from None
        return OwmResponse(name=q, main_temp=temp, main_humidity=humidity)
