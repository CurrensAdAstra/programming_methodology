"""수강 신청 일괄 처리 - 3주차 실습용 시작 코드.

자료 버전: 0.3.0
실행: python enroll.py courses.csv requests.csv

신청 파일을 한 줄씩 처리해 결과를 출력한다. 정상 신청은 올바르게 처리하지만,
오류를 알리고 처리하는 방식에 문제가 많다.
"""
import sys
from dataclasses import dataclass, field

MAX_CREDITS = 8  # 한 학생이 신청할 수 있는 최대 학점

# enroll이 돌려주는 결과 코드
OK = 0
UNKNOWN_COURSE = -1
COURSE_FULL = -2
OVER_CREDIT_LIMIT = -3
DUPLICATE = -4


@dataclass
class Course:
    code: str
    name: str
    credits: int
    capacity: int
    students: list[str] = field(default_factory=list)


def load_courses(path: str) -> dict[str, Course]:
    """과목 목록 CSV(code,name,credits,capacity)를 읽어 과목 코드로 찾는 사전을 만든다."""
    courses = {}
    file = open(path, encoding="utf-8")
    for line in file.readlines()[1:]:
        try:
            code, name, credits, capacity = line.strip().split(",")
            courses[code] = Course(code, name, int(credits), int(capacity))
        except Exception:
            continue
    file.close()
    return courses


def parse_request(line: str) -> tuple[str, str]:
    """'학번,과목코드' 한 줄을 (학번, 과목 코드)로 나눈다."""
    parts = line.strip().split(",")
    assert len(parts) == 2
    student, code = parts
    assert len(student) == 8 and student.isdigit()
    return student, code


def enroll(courses: dict[str, Course], credits: dict[str, int], student: str, code: str) -> int:
    """신청 한 건을 처리하고 결과 코드를 돌려준다."""
    if code not in courses:
        return UNKNOWN_COURSE
    course = courses[code]
    if student in course.students:
        return DUPLICATE
    if len(course.students) >= course.capacity:
        return COURSE_FULL
    if credits.get(student, 0) + course.credits > MAX_CREDITS:
        return OVER_CREDIT_LIMIT
    course.students.append(student)
    credits[student] = credits.get(student, 0) + course.credits
    return OK


def main() -> None:
    courses = load_courses(sys.argv[1])
    credits: dict[str, int] = {}
    succeeded = 0
    rejected = []
    file = open(sys.argv[2], encoding="utf-8")
    for line_no, line in enumerate(file.readlines()[1:], 2):
        try:
            student, code = parse_request(line)
        except Exception:
            rejected.append((line_no, "형식 오류"))
            continue
        result = enroll(courses, credits, student, code)
        if result == UNKNOWN_COURSE:
            rejected.append((line_no, "없는 과목"))
        else:
            succeeded += 1

    print(f"처리 결과: 성공 {succeeded}건, 거절 {len(rejected)}건")
    for course in courses.values():
        print(f"{course.code} {course.name}: {len(course.students)}/{course.capacity}명")
    for student in sorted(credits):
        print(f"{student}: {credits[student]}학점")
    for line_no, reason in rejected:
        print(f"{line_no}행 거절: {reason}")


if __name__ == "__main__":
    main()
