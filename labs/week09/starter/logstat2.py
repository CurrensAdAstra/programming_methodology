"""접속 로그 분석기 2 - 9주차 실습용 시작 코드.

자료 버전: 0.3.0
실행: python logstat2.py 40000

7주차의 분석기에 기능 네 개를 더한 것이다. 결과는 올바르지만 네 기능 모두 개선할 곳이 있다.
"""
import re
import sys
from dataclasses import dataclass
from datetime import datetime

from make_log import make_log

FORMAT = "%Y-%m-%d %H:%M:%S"

RULES = [
    (re.compile(r"^/admin(/.*)?$"), "관리"),
    (re.compile(r"^/api/v\d+/.*$"), "API"),
    (re.compile(r"^/static/.*\.(css|js|png|jpg)$"), "정적 파일"),
    (re.compile(r"^/(login|logout)$"), "인증"),
    (re.compile(r"^/(cart|order)$"), "주문"),
    (re.compile(r"^/search$"), "검색"),
    (re.compile(r"^/help(/.*)?$"), "도움말"),
    (re.compile(r"^/event/\d{4}/.*$"), "행사"),
    (re.compile(r"^/user/[a-z0-9]+/profile$"), "프로필"),
    (re.compile(r"^/item/\d+$"), "상품"),
]


@dataclass(frozen=True)
class Record:
    timestamp: str  # "2026-03-01 10:15:01"
    user: str
    path: str
    status: int
    elapsed_ms: int


def parse(lines: list[str]) -> list[Record]:
    """로그 줄들을 Record 목록으로 바꾼다."""
    records = []
    for line in lines:
        day, clock, user, path, status, elapsed = line.split()
        records.append(Record(f"{day} {clock}", user, path, int(status), int(elapsed)))
    return records


def daily_latency(records: list[Record]) -> dict[str, float]:
    """날짜별 평균 응답 시간(ms)."""
    totals: dict[str, int] = {}
    counts: dict[str, int] = {}
    for record in records:
        moment = datetime.strptime(record.timestamp, FORMAT)
        day = moment.strftime("%Y-%m-%d")
        totals[day] = totals.get(day, 0) + record.elapsed_ms
        counts[day] = counts.get(day, 0) + 1
    return {day: totals[day] / counts[day] for day in sorted(totals)}


def error_rate(lines: list[str]) -> float:
    """상태 코드가 500 이상인 요청의 비율."""
    records = parse(lines)
    errors = [record for record in records if record.status >= 500]
    return len(errors) / len(records)


def process_queue(records: list[Record]) -> int:
    """요청을 도착 순서대로 처리한다. 500 응답은 한 번만 맨 뒤에 다시 넣어 재시도한다.

    처리한 총 건수(재시도 포함)를 반환한다.
    """
    queue = [(record, False) for record in records]
    processed = 0
    while queue:
        record, is_retry = queue.pop(0)
        processed += 1
        if record.status >= 500 and not is_retry:
            queue.append((record, True))
    return processed


def classify(path: str) -> str:
    """경로를 분류 이름으로 바꾼다. 어느 규칙에도 맞지 않으면 '기타'."""
    for pattern, label in RULES:
        if pattern.match(path):
            return label
    return "기타"


def category_counts(records: list[Record]) -> dict[str, int]:
    """분류별 요청 수."""
    counts: dict[str, int] = {}
    for record in records:
        label = classify(record.path)
        counts[label] = counts.get(label, 0) + 1
    return counts


def analyze(lines: list[str]) -> str:
    """네 가지 분석 결과를 여러 줄 문자열로 만든다."""
    records = parse(lines)
    report = []
    for day, average in daily_latency(records).items():
        report.append(f"{day} 평균 응답: {average:.1f}ms")
    report.append(f"오류율: {error_rate(lines):.2%}")
    report.append(f"처리 건수(재시도 포함): {process_queue(records)}")
    for label, count in sorted(category_counts(records).items()):
        report.append(f"{label}: {count}")
    return "\n".join(report)


if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 40_000
    print(analyze(make_log(size)))
