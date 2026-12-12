"""7주차 실습 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q
개선 전후 모두 통과해야 한다. 성능을 고치다 결과가 바뀌지 않았는지 지키는 역할이다.
"""
from logstat import analyze, latency_summary, parse, percentile, unique_users
from make_log import make_log

SAMPLE = [
    "2026-03-01 10:00:00 u2 /a 200 30",
    "2026-03-01 10:00:01 u1 /b 404 10",
    "2026-03-01 10:00:02 u2 /a 200 20",
    "2026-03-01 10:00:03 u3 /c 500 40",
]


def test_unique_users_keeps_first_seen_order():
    assert unique_users(parse(SAMPLE)) == ["u2", "u1", "u3"]


def test_unique_users_empty():
    assert unique_users([]) == []


def test_percentile_and_summary():
    assert percentile([30, 10, 20, 40], 50) == 30
    assert latency_summary(parse(SAMPLE)) == {"p50": 30, "p90": 40, "p99": 40}


def test_report_small():
    assert analyze(SAMPLE).splitlines() == [
        "요청 수: 4",
        "사용자 수: 3",
        "상태 200: 2",
        "상태 404: 1",
        "상태 500: 1",
        "p50: 30ms",
        "p90: 40ms",
        "p99: 40ms",
        "느린 요청: 2026-03-01 10:00:03 /c 40ms",
        "느린 요청: 2026-03-01 10:00:00 /a 30ms",
        "느린 요청: 2026-03-01 10:00:02 /a 20ms",
    ]


def test_report_fixed_log_is_unchanged():
    """고정된 2,000줄 로그의 보고서 앞부분. 개선 전에 기록한 값이다."""
    assert analyze(make_log(2_000)).splitlines()[:2] == ["요청 수: 2000", "사용자 수: 863"]
