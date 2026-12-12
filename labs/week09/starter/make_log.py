"""접속 로그 생성기 - 7, 9주차 실습 공용. 자료 버전: 0.3.0 (7주차와 같은 파일)

같은 n과 seed를 주면 항상 같은 로그가 나온다. 측정을 반복할 수 있게 하기 위해서다.
"""
import random

PATHS = ["/", "/login", "/logout", "/search", "/cart", "/order", "/help"] + [
    f"/item/{number}" for number in range(1, 41)
]
STATUSES = [200] * 90 + [404] * 6 + [500] * 4


def make_log(n: int, seed: int = 7) -> list[str]:
    """'날짜 시각 사용자 경로 상태 응답시간' 형식의 줄을 n개 만든다."""
    rng = random.Random(seed)
    users = max(1, n // 2)
    lines = []
    for index in range(n):
        day = 1 + index * 7 // n
        second = rng.randrange(86_400)
        stamp = f"2026-03-{day:02d} {second // 3600:02d}:{second % 3600 // 60:02d}:{second % 60:02d}"
        user = f"u{rng.randrange(users):06d}"
        lines.append(f"{stamp} {user} {rng.choice(PATHS)} {rng.choice(STATUSES)} {rng.randrange(5, 900)}")
    return lines
