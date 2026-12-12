"""경계 입력 비교 - 1주차 실습 3. 자료 버전: 0.3.0

실행: python check_inputs.py
같은 입력을 grades_a와 grades_b에 넣고, 결과나 예외를 나란히 출력한다.
"""
import contextlib
import io

import grades_a
import grades_b

CASES = [
    ("보통 입력", [95, 85, 75]),
    ("빈 목록", []),
    ("80점 한 명", [80]),
    ("범위 밖 101점", [101]),
    ("음수 -5점", [-5]),
    ("소수 89.5점", [89.5]),
]


def run(module, scores):
    """summarize와 letter_grade를 실행해 결과를 한 줄로 만든다."""
    # 진단용 도구라서 어떤 예외든 잡아서 보여 준다. 3주차에 이런 코드를 언제 써도 되는지 다룬다.
    try:
        with contextlib.redirect_stdout(io.StringIO()):  # A가 안에서 print하는 것을 숨긴다
            average, distribution = module.summarize(scores)
        letters = [module.letter_grade(score) for score in scores]
        counted = {letter: count for letter, count in distribution.items() if count}
        return f"평균 {average} / 분포 {counted} / 개별 등급 {letters}"
    except Exception as error:
        return f"{type(error).__name__}: {error}"


if __name__ == "__main__":
    for title, scores in CASES:
        print(f"[{title}] 입력 {scores}")
        print(f"  A: {run(grades_a, scores)}")
        print(f"  B: {run(grades_b, scores)}")
