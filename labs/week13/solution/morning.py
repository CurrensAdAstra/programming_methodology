"""아침 알림 보내기 - 13주차 실습 4 예시 풀이.

자료 버전: 0.3.0

이 파일은 부품을 만들어 조립하는 일만 한다(11주차의 조립 지점).
알림을 만들어 보내는 일은 briefing.MorningBriefing(퍼사드)이 한다.
"""
import logging
import time
from datetime import date

from adapters import KmaAdapter
from briefing import MorningBriefing
from kma_client import KmaClient
from notifiers import EmailNotifier, NotifierGroup, SmsNotifier
from providers import CachingProvider, LoggingProvider
from schedule import SAMPLE_EVENTS, Calendar


def build_briefing() -> MorningBriefing:
    """부품을 만들어 조립한다. 날씨 서비스나 받는 사람을 바꿀 때는 여기만 고친다."""
    weather = CachingProvider(LoggingProvider(KmaAdapter(KmaClient())), clock=time.monotonic)
    notifier = NotifierGroup("나", [EmailNotifier("me@example.com"), SmsNotifier("010-0000-0000")])
    return MorningBriefing(weather, Calendar(SAMPLE_EVENTS), notifier, city="서울")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    print(build_briefing().send(date(2026, 3, 2)))


if __name__ == "__main__":
    main()
