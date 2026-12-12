"""산술 평균의 입력 계약을 명시한 예제."""


def average(values: list[float]) -> float:
    """비어 있지 않은 숫자 목록의 산술 평균을 반환한다."""
    if not values:
        raise ValueError("평균을 구할 값이 없습니다")
    return sum(values) / len(values)


if __name__ == "__main__":
    print(average([2, 4, 6]))  # 4.0
