"""보고서 일련번호 - 12주차 실습 4용 시작 코드.

자료 버전: 0.3.0

보고서를 발행할 때마다 R-0001, R-0002, ... 번호를 붙인다.
번호를 세는 ReportNumberer는 프로그램 전체에 하나만 있도록 싱글턴으로 만들었다.
실습 4에서 테스트의 결과가 실행 순서에 따라 바뀌는 것을 확인하고,
번호기를 인자로 받도록(주입) 바꾼다.
"""


class ReportNumberer:
    """보고서 번호를 차례로 나눠 준다. 프로그램 전체에 하나만 있다."""

    _instance: "ReportNumberer | None" = None

    def __init__(self) -> None:
        self.last = 0

    @classmethod
    def instance(cls) -> "ReportNumberer":
        """하나뿐인 번호기를 돌려준다. 처음 부를 때 만든다."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def next_number(self) -> str:
        self.last += 1
        return f"R-{self.last:04d}"


def issue(title: str) -> str:
    """보고서를 발행하고 '번호 제목' 문자열을 돌려준다."""
    number = ReportNumberer.instance().next_number()
    return f"{number} {title}"


if __name__ == "__main__":
    for title in ["중간고사 성적", "기말고사 성적"]:
        print(issue(title))
