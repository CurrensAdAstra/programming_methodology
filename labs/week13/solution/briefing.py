"""아침 알림 퍼사드 - 13주차 실습 4 예시 풀이.

자료 버전: 0.3.0

MorningBriefing은 아침 알림에 필요한 부품(날씨, 일정, 알림 발송)을 감추고 send 하나를 내놓는다.
쓰는 쪽은 부품이 어떻게 생겼는지, 어떤 순서로 불러야 하는지, 날씨를 못 가져오면 어떻게 하는지 몰라도 된다.
부품을 만드는 일은 하지 않는다. 만들어진 부품을 받아 쓴다(조립은 morning.build_briefing).
"""
from datetime import date

from notifiers import Notifier
from schedule import Calendar
from weather import UnknownCityError, WeatherProvider


class MorningBriefing:
    def __init__(self, weather: WeatherProvider, calendar: Calendar, notifier: Notifier, city: str) -> None:
        self.weather = weather
        self.calendar = calendar
        self.notifier = notifier
        self.city = city

    def send(self, day: date) -> str:
        """day의 아침 알림을 만들어 보내고, 보낸 메시지를 돌려준다.

        메시지는 두 줄이다.
            [3월 2일 아침 알림] 서울 18.5도, 습도 60%
            일정 2개: 09:00 프로그래밍 방법론, 14:00 팀 회의
        날씨를 가져오지 못하면(ConnectionError, UnknownCityError) 첫 줄의 날씨 부분을
        "서울 날씨 정보를 가져오지 못했습니다"로 바꾸어 보낸다. 일정이 없으면 둘째 줄은 "일정 없음"이다.
        """
        message = f"[{day.month}월 {day.day}일 아침 알림] {self._weather_line()}\n{self._event_line(day)}"
        self.notifier.send(message)
        return message

    def _weather_line(self) -> str:
        try:
            weather = self.weather.current(self.city)
        except (ConnectionError, UnknownCityError):
            return f"{self.city} 날씨 정보를 가져오지 못했습니다"
        return f"{self.city} {weather.temperature_c:.1f}도, 습도 {weather.humidity}%"

    def _event_line(self, day: date) -> str:
        events = self.calendar.events_on(day)
        if not events:
            return "일정 없음"
        return f"일정 {len(events)}개: " + ", ".join(f"{event.start:%H:%M} {event.title}" for event in events)
