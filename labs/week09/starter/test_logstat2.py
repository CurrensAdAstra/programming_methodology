"""9주차 실습 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q
개선 전후 모두 통과해야 한다. 네 기능의 결과를 고정해 둔 것이다.
"""
import pytest

from logstat2 import analyze, category_counts, classify, daily_latency, error_rate, parse, process_queue
from make_log import make_log

SAMPLE = [
    "2026-03-01 10:00:00 u2 /item/3 200 30",
    "2026-03-01 23:59:59 u1 /login 500 10",
    "2026-03-02 00:00:00 u2 /cart 200 20",
    "2026-03-02 10:00:03 u3 /nowhere 503 40",
]


def test_daily_latency_groups_by_date():
    assert daily_latency(parse(SAMPLE)) == {"2026-03-01": 20.0, "2026-03-02": 30.0}


def test_error_rate():
    assert error_rate(SAMPLE) == pytest.approx(0.5)


def test_process_queue_retries_each_error_once():
    assert process_queue(parse(SAMPLE)) == 6
    assert process_queue([]) == 0


@pytest.mark.parametrize(
    ("path", "label"),
    [("/item/3", "상품"), ("/login", "인증"), ("/cart", "주문"), ("/search", "검색"), ("/item/x", "기타"), ("/", "기타")],
)
def test_classify(path, label):
    assert classify(path) == label


def test_category_counts():
    assert category_counts(parse(SAMPLE)) == {"상품": 1, "인증": 1, "주문": 1, "기타": 1}


def test_report_fixed_log_is_unchanged():
    """고정된 2,000줄 로그의 보고서 전체. 개선 전에 기록한 값이다."""
    assert analyze(make_log(2_000)).splitlines() == EXPECTED


EXPECTED = [
    "2026-03-01 평균 응답: 437.4ms",
    "2026-03-02 평균 응답: 465.1ms",
    "2026-03-03 평균 응답: 459.2ms",
    "2026-03-04 평균 응답: 458.2ms",
    "2026-03-05 평균 응답: 447.7ms",
    "2026-03-06 평균 응답: 474.0ms",
    "2026-03-07 평균 응답: 445.7ms",
    "오류율: 3.65%",
    "처리 건수(재시도 포함): 2073",
    "검색: 53",
    "기타: 48",
    "도움말: 57",
    "상품: 1671",
    "인증: 80",
    "주문: 91"
]
