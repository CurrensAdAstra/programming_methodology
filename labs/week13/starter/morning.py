"""아침 알림 보내기 - 13주차 실습 4용 시작 코드.

자료 버전: 0.3.0

알림 하나를 보내려고 부품을 모두 직접 만들고, 순서대로 부르고, 오류를 처리하고, 메시지를 만든다.
알림을 보내는 곳이 늘어나면(예: 웹 화면의 "지금 보내기" 버튼, 매시간 보내는 알림) 이 코드를 통째로 복사하게 된다.
실습 4에서 메시지를 만들어 보내는 일은 briefing.MorningBriefing(퍼사드)으로 옮기고,
이 파일에는 부품을 만들어 조립하는 일만 남긴다.
"""
import logging
from datetime import date

from adapters import KmaAdapter
from kma_client import KmaClient
from notifiers import EmailNotifier
from providers import LoggingProvider
from schedule import SAMPLE_EVENTS, Calendar
from weather import UnknownCityError


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    weather_provider = LoggingProvider(KmaAdapter(KmaClient()))
    calendar = Calendar(SAMPLE_EVENTS)
    notifier = EmailNotifier("me@example.com")
    city = "서울"
    today = date(2026, 3, 2)

    try:
        weather = weather_provider.current(city)
        weather_line = f"{city} {weather.temperature_c:.1f}도, 습도 {weather.humidity}%"
    except (ConnectionError, UnknownCityError):
        weather_line = f"{city} 날씨 정보를 가져오지 못했습니다"

    events = calendar.events_on(today)
    if events:
        event_line = f"일정 {len(events)}개: " + ", ".join(f"{event.start:%H:%M} {event.title}" for event in events)
    else:
        event_line = "일정 없음"

    message = f"[{today.month}월 {today.day}일 아침 알림] {weather_line}\n{event_line}"
    notifier.send(message)
    print(message)


if __name__ == "__main__":
    main()
