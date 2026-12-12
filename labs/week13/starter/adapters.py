"""날씨 서비스 어댑터 - 13주차 실습 1용 시작 코드.

자료 버전: 0.3.0

두 날씨 서비스(kma_client, owm_client)는 묻는 방법, 돌려주는 모양, 단위, 예외가 모두 다르다.
어댑터는 서비스 하나를 우리 약속(weather.WeatherProvider)에 맞춘다.
KmaAdapter는 채워 두었다. 실습 1에서 OwmAdapter를 완성한다.
"""
from kma_client import KmaClient
from owm_client import OwmClient
from weather import UnknownCityError, Weather

ZERO_CELSIUS_IN_KELVIN = 273.15


class KmaAdapter:
    """기상청 클라이언트를 WeatherProvider 약속에 맞춘다."""

    STATIONS = {"서울": "108", "부산": "159", "대전": "133"}  # 도시 이름 -> 관측소 번호

    def __init__(self, client: KmaClient) -> None:
        self.client = client

    def current(self, city: str) -> Weather:
        """city의 현재 날씨."""
        try:
            station = self.STATIONS[city]
        except KeyError:
            raise UnknownCityError(city) from None
        data = self.client.get_observation(station)
        return Weather(city=city, temperature_c=float(data["T1H"]), humidity=int(data["REH"]))


class OwmAdapter:
    """해외 날씨 서비스 클라이언트를 WeatherProvider 약속에 맞춘다.

    - 도시 이름을 CITY_NAMES로 영문 이름으로 바꾸어 묻는다. 표에 없으면 UnknownCityError.
    - 서비스가 도시를 모르면(OwmError) UnknownCityError로 바꾸어 던진다. 원래 예외는 연결해 둔다.
    - 기온은 켈빈에서 섭씨로 바꾸고 소수 첫째 자리로 반올림한다.
    """

    CITY_NAMES = {"서울": "Seoul", "부산": "Busan", "대전": "Daejeon"}

    def __init__(self, client: OwmClient) -> None:
        self.client = client

    def current(self, city: str) -> Weather:
        raise NotImplementedError("실습 1")
