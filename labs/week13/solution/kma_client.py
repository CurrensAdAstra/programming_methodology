"""기상청 관측 자료 클라이언트를 흉내 낸 모듈 - 13주차 실습.

자료 버전: 0.3.0

외부 라이브러리라고 가정한다. 고치지 않는다.
- 도시 이름 대신 관측소 번호로 묻는다.
- 결과는 사전이고 값은 모두 문자열이다. T1H는 기온(섭씨), REH는 습도(퍼센트).
- 불안정한 네트워크를 흉내 내기 위해, 처음 fail_times번의 요청은 ConnectionError를 낸다.
"""

_OBSERVATIONS = {
    "108": {"T1H": "18.5", "REH": "60"},  # 서울
    "159": {"T1H": "21.0", "REH": "72"},  # 부산
    "133": {"T1H": "17.2", "REH": "55"},  # 대전
}


class KmaClient:
    def __init__(self, fail_times: int = 0) -> None:
        self.fail_times = fail_times
        self.calls = 0  # 지금까지 받은 요청 수

    def get_observation(self, station_id: str) -> dict[str, str]:
        self.calls += 1
        if self.calls <= self.fail_times:
            raise ConnectionError("기상청 서버에 연결하지 못했습니다")
        try:
            return dict(_OBSERVATIONS[station_id])
        except KeyError:
            raise LookupError(f"없는 관측소: {station_id}") from None
