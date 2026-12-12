"""수강 신청 일괄 처리 - 3주차 실습 예시 풀이.

자료 버전: 0.3.0
실행: python enroll.py courses.csv requests.csv

신청 파일을 한 줄씩 처리해 결과를 출력한다.

오류 처리 정책
- 신청 한 건의 문제(EnrollmentError): 그 건만 거절하고 이유를 기록한 뒤 다음 건을 처리한다.
- 과목 목록의 문제(CatalogError)나 파일을 열 수 없는 문제(OSError): 신청을 처리할 수 없으므로
  무엇이 잘못됐는지 알리고 종료 코드 1로 끝낸다.
"""
import sys
from dataclasses import dataclass, field

MAX_CREDITS = 8  # 한 학생이 신청할 수 있는 최대 학점
STUDENT_ID_LENGTH = 8  # 학번 자릿수



class CatalogError(Exception):
    """과목 목록 파일이 잘못되었다. 신청을 처리할 수 없으므로 프로그램을 멈춘다."""


class EnrollmentError(Exception):
    """신청 한 건을 받아들일 수 없다. 그 건만 거절하고 다음 신청을 계속 처리한다."""


class InvalidRequestError(EnrollmentError):
    """신청 줄의 형식이나 학번이 잘못되었다."""


class UnknownCourseError(EnrollmentError):
    """과목 목록에 없는 과목 코드다."""


class DuplicateRequestError(EnrollmentError):
    """같은 학생이 같은 과목을 이미 신청했다."""


class CourseFullError(EnrollmentError):
    """정원이 찼다."""


class CreditLimitError(EnrollmentError):
    """신청하면 최대 학점을 넘는다."""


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
    with open(path, encoding="utf-8") as file:  # [실습 4] 예외가 나도 파일이 닫힌다
        lines = file.readlines()
    for line_no, line in enumerate(lines[1:], 2):
        fields = line.strip().split(",")
        if len(fields) != 4:
            raise CatalogError(f"{path} {line_no}행: 칸이 4개여야 하는데 {len(fields)}개다")
        code, name, credits, capacity = fields
        try:
            courses[code] = Course(code, name, int(credits), int(capacity))
        except ValueError as error:
            raise CatalogError(f"{path} {line_no}행: 학점과 정원은 정수여야 한다: {line.strip()!r}") from error
    return courses


def parse_request(line: str) -> tuple[str, str]:
    """'학번,과목코드' 한 줄을 (학번, 과목 코드)로 나눈다."""
    fields = line.strip().split(",")
    if len(fields) != 2:
        raise InvalidRequestError(f"형식 오류: '학번,과목코드' 두 칸이어야 하는데 {len(fields)}칸이다")
    student, code = fields
    if len(student) != STUDENT_ID_LENGTH or not student.isdigit():
        raise InvalidRequestError(f"학번은 숫자 {STUDENT_ID_LENGTH}자리여야 한다: {student!r}")
    return student, code


def enroll(courses: dict[str, Course], credits: dict[str, int], student: str, code: str) -> None:
    """신청 한 건을 처리한다. 받아들일 수 없으면 EnrollmentError의 하위 예외를 낸다."""
    course = courses.get(code)
    if course is None:
        raise UnknownCourseError(f"없는 과목: {code!r}")
    if student in course.students:
        raise DuplicateRequestError(f"이미 신청한 과목: {student}, {code}")
    if len(course.students) >= course.capacity:
        raise CourseFullError(f"정원 초과: {code}, 정원 {course.capacity}명")
    current = credits.get(student, 0)
    if current + course.credits > MAX_CREDITS:
        raise CreditLimitError(
            f"학점 초과: {student}, 현재 {current}학점 + {course.credits}학점 > 최대 {MAX_CREDITS}학점"
        )
    course.students.append(student)
    credits[student] = current + course.credits
    # 내부 불변식: 위의 검사를 통과했다면 최대 학점을 넘을 수 없다. 넘었다면 이 함수의 결함이다.
    assert credits[student] <= MAX_CREDITS


def main(argv: list[str]) -> int:
    """argv: [과목 목록 CSV, 신청 CSV]. 정상 종료면 0, 처리할 수 없으면 1을 돌려준다."""
    # [실습 4] 프로그램을 멈춰야 하는 오류는 여기 한 곳에서 사용자에게 알린다.
    try:
        courses = load_courses(argv[0])
        with open(argv[1], encoding="utf-8") as file:
            lines = file.readlines()
    except (CatalogError, OSError) as error:
        print(f"오류: {error}", file=sys.stderr)
        return 1

    credits: dict[str, int] = {}
    succeeded = 0
    rejected = []
    for line_no, line in enumerate(lines[1:], 2):
        try:
            student, code = parse_request(line)
            enroll(courses, credits, student, code)
        except EnrollmentError as error:
            rejected.append((line_no, str(error)))
            continue
        succeeded += 1

    print(f"처리 결과: 성공 {succeeded}건, 거절 {len(rejected)}건")
    for course in courses.values():
        print(f"{course.code} {course.name}: {len(course.students)}/{course.capacity}명")
    for student in sorted(credits):
        print(f"{student}: {credits[student]}학점")
    for line_no, reason in rejected:
        print(f"{line_no}행 거절: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
