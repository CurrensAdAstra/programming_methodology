"""성적 처리 A - 1주차 실습. 자료 버전: 0.3.0

grades_b.py와 같은 일을 한다. 비교하려고 일부러 읽기 어렵게 쓴 코드다.
"""


def letter_grade(x):
    if x >= 90:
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
    c = [0, 0, 0, 0, 0]
    for i in l:
        t = t + i
        if i >= 90:
            c[0] = c[0] + 1
        elif i > 80:
            c[1] = c[1] + 1
        elif i >= 70:
            c[2] = c[2] + 1
        elif i >= 60:
            c[3] = c[3] + 1
        else:
            c[4] = c[4] + 1
    r = {"A": c[0], "B": c[1], "C": c[2], "D": c[3], "F": c[4]}
    print("평균", t / len(l))
    return round(t / len(l), 1), r
