"""접속 로그 분석기 2 - 9주차 실습 예시 풀이.

자료 버전: 0.3.0
실행: python logstat2.py 40000

네 기능을 각각 한 곳씩 고친 버전이다. 고친 곳에 [수정] 주석이 있다.
"""
import re
import sys
from collections import deque
from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache

from make_log import make_log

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


def iter_records(lines: list[str]) -> Iterator[Record]:
    """[수정 2] 로그 줄을 Record로 하나씩 내준다. 전체 목록을 만들지 않는다."""
    for line in lines:
        day, clock, user, path, status, elapsed = line.split()
        yield Record(f"{day} {clock}", user, path, int(status), int(elapsed))


def parse(lines: list[str]) -> list[Record]:
    """로그 줄들을 Record 목록으로 바꾼다."""
    return list(iter_records(lines))


def daily_latency(records: list[Record]) -> dict[str, float]:
    """날짜별 평균 응답 시간(ms)."""
    totals: dict[str, int] = {}
    counts: dict[str, int] = {}
    for record in records:
        # [수정 1] 날짜는 문자열의 앞 10글자다. 날짜 객체로 바꿨다가 다시 문자열로 만들 필요가 없다.
        day = record.timestamp[:10]
        totals[day] = totals.get(day, 0) + record.elapsed_ms
        counts[day] = counts.get(day, 0) + 1
    return {day: totals[day] / counts[day] for day in sorted(totals)}


def error_rate(lines: list[str]) -> float:
    """상태 코드가 500 이상인 요청의 비율."""
    # [수정 2] 한 번 훑으면서 개수만 센다. Record 목록과 오류 목록을 메모리에 쌓지 않는다.
    total = 0
    errors = 0
    for record in iter_records(lines):
        total += 1
        if record.status >= 500:
            errors += 1
    return errors / total


def process_queue(records: list[Record]) -> int:
    """요청을 도착 순서대로 처리한다. 500 응답은 한 번만 맨 뒤에 다시 넣어 재시도한다.

    처리한 총 건수(재시도 포함)를 반환한다.
    """
    # [수정 3] 리스트의 pop(0)은 남은 원소를 모두 한 칸씩 당긴다. deque는 양 끝에서 넣고 빼는 비용이 일정하다.
    queue = deque((record, False) for record in records)
    processed = 0
    while queue:
        record, is_retry = queue.popleft()
        processed += 1
        if record.status >= 500 and not is_retry:
            queue.append((record, True))
    return processed


@lru_cache(maxsize=1024)  # [수정 4] 같은 경로는 한 번만 계산한다. 경로 종류가 적어 캐시가 작게 유지된다.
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
