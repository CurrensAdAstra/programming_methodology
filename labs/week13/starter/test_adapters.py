"""실습 1: 어댑터. 자료 버전: 0.3.0"""
import pytest

from adapters import KmaAdapter, OwmAdapter
from kma_client import KmaClient
from owm_client import OwmClient, OwmError
from weather import UnknownCityError, Weather


def test_kma_seoul():
    assert KmaAdapter(KmaClient()).current("서울") == Weather("서울", 18.5, 60)


def test_kma_unknown_city():
    with pytest.raises(UnknownCityError):
        KmaAdapter(KmaClient()).current("제주")


def test_owm_seoul():
    assert OwmAdapter(OwmClient()).current("서울") == Weather("서울", 18.6, 61)


def test_owm_busan():
    assert OwmAdapter(OwmClient()).current("부산") == Weather("부산", 21.2, 70)


def test_owm_city_not_in_table():
    with pytest.raises(UnknownCityError):
        OwmAdapter(OwmClient()).current("제주")


def test_owm_city_unknown_to_service_keeps_cause():
    with pytest.raises(UnknownCityError) as caught:
        OwmAdapter(OwmClient()).current("대전")
    assert isinstance(caught.value.__cause__, OwmError)


# 두 어댑터 모두 WeatherProvider의 약속을 지키는지 같은 테스트로 확인한다(11주차의 계약 테스트).
@pytest.mark.parametrize("provider", [KmaAdapter(KmaClient()), OwmAdapter(OwmClient())], ids=["kma", "owm"])
def test_provider_keeps_the_promise(provider):
    weather = provider.current("서울")
    assert weather.city == "서울"
    assert isinstance(weather.temperature_c, float)
    assert isinstance(weather.humidity, int)
    with pytest.raises(UnknownCityError):
        provider.current("화성")
