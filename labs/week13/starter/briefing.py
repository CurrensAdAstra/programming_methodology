"""아침 알림 퍼사드 - 13주차 실습 4용 시작 코드.

자료 버전: 0.3.0

MorningBriefing은 아침 알림에 필요한 부품(날씨, 일정, 알림 발송)을 감추고 send 하나를 내놓는다.
쓰는 쪽은 부품이 어떻게 생겼는지, 어떤 순서로 불러야 하는지, 날씨를 못 가져오면 어떻게 하는지 몰라도 된다.
"""
from datetime import date

from notifiers import Notifier
from schedule import Calendar
from weather import WeatherProvider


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
        raise NotImplementedError("실습 4: morning.py의 main에서 옮겨 온다")
