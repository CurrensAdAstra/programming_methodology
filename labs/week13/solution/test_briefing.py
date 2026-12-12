"""실습 4: 퍼사드. 자료 버전: 0.3.0"""
from datetime import date

import pytest

from briefing import MorningBriefing
from notifiers import EmailNotifier, NotifierGroup, SmsNotifier
from schedule import SAMPLE_EVENTS, Calendar
from weather import UnknownCityError, Weather

MARCH_2 = date(2026, 3, 2)
EXPECTED = "[3월 2일 아침 알림] 서울 18.5도, 습도 60%\n일정 2개: 09:00 프로그래밍 방법론, 14:00 팀 회의"


class StubWeather:
    """정해진 날씨를 돌려주거나, 정해진 예외를 낸다."""

    def __init__(self, error=None):
        self.error = error

    def current(self, city):
        if self.error is not None:
            raise self.error
        return Weather(city, 18.5, 60)


def make_briefing(weather, notifier):
    return MorningBriefing(weather, Calendar(SAMPLE_EVENTS), notifier, city="서울")


def test_message_with_weather_and_events():
    email = EmailNotifier("me@example.com")
    message = make_briefing(StubWeather(), email).send(MARCH_2)
    assert message == EXPECTED
    assert email.sent == [EXPECTED]


def test_message_without_events():
    message = make_briefing(StubWeather(), EmailNotifier("me@example.com")).send(date(2026, 3, 4))
    assert message == "[3월 4일 아침 알림] 서울 18.5도, 습도 60%\n일정 없음"


@pytest.mark.parametrize("error", [ConnectionError("끊김"), UnknownCityError("서울")], ids=["connection", "unknown"])
def test_weather_failure_still_sends(error):
    message = make_briefing(StubWeather(error), EmailNotifier("me@example.com")).send(MARCH_2)
    assert message.split("\n")[0] == "[3월 2일 아침 알림] 서울 날씨 정보를 가져오지 못했습니다"


def test_briefing_sends_to_group():
    email, sms = EmailNotifier("me@example.com"), SmsNotifier("010-0000-0000")
    make_briefing(StubWeather(), NotifierGroup("나", [email, sms])).send(MARCH_2)
    assert email.sent == [EXPECTED]
    assert sms.sent == [EXPECTED.split("\n")[0]]


def test_assembled_program_sends_briefing():
    from morning import build_briefing  # 실습 4에서 만든다

    assert build_briefing().send(MARCH_2) == EXPECTED
