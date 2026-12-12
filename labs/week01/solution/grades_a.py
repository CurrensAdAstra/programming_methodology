"""성적 처리 A - 1주차 실습. 자료 버전: 0.3.0

실습 4의 변경 요청(A+ 신설)을 반영한 예시 풀이. 고친 곳에 [변경], [수정] 주석이 있다.
변경을 위해 두 함수의 여러 곳을 고쳐야 했다는 점이 이 실습의 요점이다.
"""


def letter_grade(x):
    if x >= 95:  # [변경 1]
        return "A+"
    elif x >= 90:
        return "A"
    elif x >= 80:
        return "B"
    elif x >= 70:
        return "C"
    elif x >= 60:
        return "D"
    return "F"


def summarize(l):
    t = 0
    c = [0, 0, 0, 0, 0, 0]  # [변경 2] 칸 하나 추가
    for i in l:
        t = t + i
        if i >= 95:  # [변경 3]
            c[5] = c[5] + 1
        elif i >= 90:
            c[0] = c[0] + 1
        elif i >= 80:  # [수정] 실습 3에서 찾은 불일치: > 를 >= 로
            c[1] = c[1] + 1
        elif i >= 70:
            c[2] = c[2] + 1
        elif i >= 60:
            c[3] = c[3] + 1
        else:
            c[4] = c[4] + 1
    r = {"A+": c[5], "A": c[0], "B": c[1], "C": c[2], "D": c[3], "F": c[4]}  # [변경 4]
    print("평균", t / len(l))
    return round(t / len(l), 1), r
