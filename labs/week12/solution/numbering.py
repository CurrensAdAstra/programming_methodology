"""보고서 일련번호 - 12주차 실습 4 예시 풀이.

자료 버전: 0.3.0

번호기는 평범한 클래스다. "프로그램에 하나만"은 번호기가 아니라 프로그램을 조립하는 쪽(main)이
정한다. 번호기가 필요한 함수는 인자로 받는다(주입). 테스트는 테스트마다 새 번호기를 만든다.
"""


class ReportNumberer:
    """보고서 번호를 차례로 나눠 준다."""

    def __init__(self, prefix: str = "R", start: int = 0) -> None:
        self.prefix = prefix
        self.last = start  # 마지막으로 나눠 준 번호. 다시 시작할 때 저장해 둔 값을 넘긴다

    def next_number(self) -> str:
        self.last += 1
        return f"{self.prefix}-{self.last:04d}"


def issue(title: str, numberer: ReportNumberer) -> str:
    """보고서를 발행하고 '번호 제목' 문자열을 돌려준다."""
    return f"{numberer.next_number()} {title}"


def main() -> None:
    numberer = ReportNumberer()  # 프로그램에서 한 번만 만들어 필요한 곳에 넘긴다(조립 지점)
    for title in ["중간고사 성적", "기말고사 성적"]:
        print(issue(title, numberer))


if __name__ == "__main__":
    main()
