"""실습 2: 데코레이터 패턴과 Python 데코레이터. 자료 버전: 0.3.0"""
import logging

import pytest

from adapters import KmaAdapter
from kma_client import KmaClient
from providers import CachingProvider, LoggingProvider, retry
from weather import Weather


class SpyProvider:
    """받은 요청을 기록하는 가짜 제공자."""

    def __init__(self):
        self.requests = []

    def current(self, city):
        self.requests.append(city)
        return Weather(city, 10.0, 50)


class FakeClock:
    """부르면 now를 돌려주는 가짜 시계. 테스트가 now를 직접 옮긴다."""

    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def test_logging_provider_logs_request_and_result(caplog):
    caplog.set_level(logging.INFO)
    LoggingProvider(SpyProvider()).current("서울")
    assert caplog.messages == ["날씨 요청: 서울", "날씨 응답: 서울 10.0도"]


# CachingProvider
def test_cache_reuses_result_within_ttl():
    spy, clock = SpyProvider(), FakeClock()
    provider = CachingProvider(spy, clock, ttl_seconds=600)
    first = provider.current("서울")
    clock.now += 599
    assert provider.current("서울") == first
    assert spy.requests == ["서울"]


def test_cache_expires_after_ttl():
    spy, clock = SpyProvider(), FakeClock()
    provider = CachingProvider(spy, clock, ttl_seconds=600)
    provider.current("서울")
    clock.now += 600
    provider.current("서울")
    assert spy.requests == ["서울", "서울"]


def test_cache_is_kept_per_city():
    spy = SpyProvider()
    provider = CachingProvider(spy, FakeClock())
    for city in ["서울", "부산", "서울"]:
        provider.current(city)
    assert spy.requests == ["서울", "부산"]


@pytest.mark.parametrize("outside, expected_logs", [("logging", 4), ("caching", 2)])
def test_wrapping_order_changes_behavior(caplog, outside, expected_logs):
    caplog.set_level(logging.INFO)
    spy, clock = SpyProvider(), FakeClock()
    if outside == "logging":
        provider = LoggingProvider(CachingProvider(spy, clock))
    else:
        provider = CachingProvider(LoggingProvider(spy), clock)
    provider.current("서울")
    provider.current("서울")
    assert len(caplog.messages) == expected_logs


# retry
def make_flaky(failures, error=ConnectionError):
    calls = []

    def fetch():
        """잠깐씩 끊기는 함수."""
        calls.append(1)
        if len(calls) <= failures:
            raise error("끊김")
        return "자료"

    return fetch, calls


def test_retry_succeeds_after_failures(caplog):
    fetch, calls = make_flaky(failures=2)
    assert retry(times=3)(fetch)() == "자료"
    assert len(calls) == 3
    assert len(caplog.records) == 2  # 실패할 때마다 경고 하나


def test_retry_gives_up_after_times():
    fetch, calls = make_flaky(failures=3)
    with pytest.raises(ConnectionError):
        retry(times=3)(fetch)()
    assert len(calls) == 3


def test_retry_does_not_retry_other_errors():
    fetch, calls = make_flaky(failures=1, error=ValueError)
    with pytest.raises(ValueError):
        retry(times=3)(fetch)()
    assert len(calls) == 1


def test_retry_keeps_name_and_docstring():
    fetch, _ = make_flaky(failures=0)
    wrapped = retry(times=3)(fetch)
    assert wrapped.__name__ == "fetch"
    assert wrapped.__doc__ == "잠깐씩 끊기는 함수."


def test_retry_needs_at_least_one_try():
    with pytest.raises(ValueError):
        retry(times=0)


def test_kma_adapter_survives_flaky_connection():
    client = KmaClient(fail_times=2)
    assert KmaAdapter(client).current("서울").temperature_c == 18.5
    assert client.calls == 3
