"""접속 로그 분석기 - 7주차 실습용 시작 코드.

자료 버전: 0.3.0
실행: python logstat.py 20000

결과는 올바르다. 다만 입력이 커지면 느려진다.
"""
import sys
from dataclasses import dataclass

from make_log import make_log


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


def unique_users(records: list[Record]) -> list[str]:
    """처음 나타난 순서대로 중복 없는 사용자 목록."""
    seen: list[str] = []
    for record in records:
        if record.user not in seen:
            seen.append(record.user)
    return seen


def status_counts(records: list[Record]) -> dict[int, int]:
    """상태 코드별 요청 수."""
    counts: dict[int, int] = {}
    for record in records:
        counts[record.status] = counts.get(record.status, 0) + 1
    return counts


def percentile(values: list[int], percent: int) -> int:
    """정렬했을 때 percent% 위치의 값."""
    ordered = sorted(values)
    index = min(len(ordered) - 1, len(ordered) * percent // 100)
    return ordered[index]


def latency_summary(records: list[Record]) -> dict[str, int]:
    """응답 시간의 50, 90, 99번째 백분위수."""
    values = [record.elapsed_ms for record in records]
    return {f"p{percent}": percentile(values, percent) for percent in (50, 90, 99)}


def slowest(records: list[Record], count: int) -> list[Record]:
    """응답 시간이 긴 순서로 count개."""
    return sorted(records, key=lambda record: record.elapsed_ms, reverse=True)[:count]


def format_report(records: list[Record]) -> str:
    """분석 결과를 여러 줄 문자열로 만든다."""
    text = ""
    text += f"요청 수: {len(records)}\n"
    text += f"사용자 수: {len(unique_users(records))}\n"
    for status, count in sorted(status_counts(records).items()):
        text += f"상태 {status}: {count}\n"
    for name, value in latency_summary(records).items():
        text += f"{name}: {value}ms\n"
    for record in slowest(records, 3):
        text += f"느린 요청: {record.timestamp} {record.path} {record.elapsed_ms}ms\n"
    return text


def analyze(lines: list[str]) -> str:
    """로그 줄들을 받아 보고서 문자열을 반환한다."""
    return format_report(parse(lines))


if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    print(analyze(make_log(size)), end="")
