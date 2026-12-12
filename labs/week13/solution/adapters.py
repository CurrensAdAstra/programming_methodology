"""날씨 서비스 어댑터 - 13주차 실습 1 예시 풀이.

자료 버전: 0.3.0

어댑터는 서비스 하나를 우리 약속(weather.WeatherProvider)에 맞춘다.
이름, 자료의 모양, 단위, 예외를 바꾸는 일은 모두 여기서 끝낸다. 바깥에는 Weather와 UnknownCityError만 나간다.
"""
from kma_client import KmaClient
from owm_client import OwmClient, OwmError
from providers import retry
from weather import UnknownCityError, Weather

ZERO_CELSIUS_IN_KELVIN = 273.15


class KmaAdapter:
    """기상청 클라이언트를 WeatherProvider 약속에 맞춘다."""

    STATIONS = {"서울": "108", "부산": "159", "대전": "133"}  # 도시 이름 -> 관측소 번호

    def __init__(self, client: KmaClient) -> None:
        self.client = client

    @retry(times=3)  # [실습 2] 연결이 잠깐 끊겨도 세 번까지 시도한다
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
        """city의 현재 날씨."""
        try:
            name = self.CITY_NAMES[city]
        except KeyError:
            raise UnknownCityError(city) from None
        try:
            response = self.client.fetch(name)
        except OwmError as error:
            raise UnknownCityError(city) from error
        celsius = round(response.main_temp - ZERO_CELSIUS_IN_KELVIN, 1)
        return Weather(city=city, temperature_c=celsius, humidity=response.main_humidity)
