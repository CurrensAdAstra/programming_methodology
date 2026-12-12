"""도서관 연체 보고서 - 2주차 실습용 시작 코드.

자료 버전: 0.3.0
실행: python library_report.py loans.csv members.csv 2026-03-31

주어진 자료로는 출력이 맞다. 읽기 어렵게 쓴 코드를, 출력은 그대로 둔 채 고쳐 쓰는 실습이다.
"""
import csv
import sys
from datetime import date

data = []
mem = {}
TODAY = None


def load(f1, f2):
    global data, mem
    with open(f2, encoding="utf-8") as f:
        for r in csv.reader(f):
            if r[0] == "id":
                continue
            mem[r[0]] = [r[1], r[2]]
    with open(f1, encoding="utf-8") as f:
        for r in csv.reader(f):
            if r[0] == "member":
                continue
            data.append(r)


def calc(r, flag):
    d1 = date.fromisoformat(r[2])
    if r[3] == "":
        d2 = TODAY
    else:
        d2 = date.fromisoformat(r[3])
    if mem[r[0]][1] == "staff":
        d = (d2 - d1).days - 30
    else:
        d = (d2 - d1).days - 14
    if d < 0:
        d = 0
    if flag:
        return d
    if mem[r[0]][1] == "staff":
        return 0
    x = d * 100
    if x > 5000:
        x = 5000
    return x


def main():
    global TODAY
    load(sys.argv[1], sys.argv[2])
    TODAY = date.fromisoformat(sys.argv[3])
    t = {}
    late = []
    n = 0
    for r in data:
        a = calc(r, False)
        if r[0] in t:
            t[r[0]] = t[r[0]] + a
        else:
            t[r[0]] = a
        b = calc(r, True)
        if b > 0:
            n = n + 1
            late.append((mem[r[0]][0], r[1], str(b) + "일"))
    print("도서관 연체 보고서 (" + sys.argv[3] + " 기준)")
    print("=" * 30)
    print("대출 " + str(len(data)) + "건 중 연체 " + str(n) + "건")
    print()
    print("[회원별 연체료]")
    tot = 0
    for k in sorted(t):
        if t[k] > 0:
            print("  " + mem[k][0] + ": " + format(t[k], ",") + "원")
            tot = tot + t[k]
    print("  합계: " + format(tot, ",") + "원")
    print()
    print("[가장 오래 연체된 대출 3건]")
    late.sort(key=lambda x: x[2], reverse=True)
    for i in range(min(3, len(late))):
        print("  " + str(i + 1) + ". " + late[i][0] + " - " + late[i][1] + " (" + late[i][2] + ")")
    print()
    print("[미반납 도서]")
    for r in data:
        if r[3] == "":
            print("  " + mem[r[0]][0] + " - " + r[1] + " (대출일 " + r[2] + ")")


if __name__ == "__main__":
    main()
