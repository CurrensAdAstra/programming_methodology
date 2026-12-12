# 13주차. 디자인 패턴 2: 구조 패턴

**3부. 설계와 디자인 패턴** · 이론 2시간 + 실습 2시간

## 학습 목표

- 인터페이스 불일치를 Adapter로 해결할 수 있다
- 복잡한 하위 시스템을 Facade로 단순화할 수 있다
- Decorator와 Composite로 객체를 조합할 수 있다

## 이론 1교시: Adapter, Facade

- Adapter: 기존 코드를 원하는 인터페이스에 맞추기
- 외부 라이브러리 의존을 한 곳에 가두기
- Facade: 단순한 진입점 제공
- Adapter와 Facade의 차이

## 이론 2교시: Decorator, Composite

- Decorator 패턴: 상속 없이 기능 추가
- Python 데코레이터 문법과의 관계
- Composite: 부분과 전체를 같은 방식으로 다루기
- 구조 패턴 선택 기준

## 실습 (2시간): 외부 라이브러리 감싸기

따라 하기 30분, 개인 과제 70분, 풀이와 정리 20분으로 진행한다.

1. 서로 다른 두 라이브러리를 하나의 인터페이스로 Adapter 작성
2. 여러 단계의 호출을 Facade로 묶기
3. Decorator로 로깅과 캐싱 기능 추가
4. 구현체 교체 시 호출부가 바뀌지 않는지 확인, 팀 프로젝트 점검(20분)

## 제출물

- Adapter·Facade·Decorator 구현 코드와 테스트

## 사용 도구

- functools
- typing.Protocol

---

[← 12주차](week12.md) · [강의계획서](../README.md) · [14주차 →](week14.md)
