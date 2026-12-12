"""실습 3: 컴포지트. 자료 버전: 0.3.0"""
from notifiers import EmailNotifier, Notifier, NotifierGroup, SmsNotifier


def test_leaf_notifiers():
    email, sms = EmailNotifier("kim@example.com"), SmsNotifier("010-1111-2222")
    email.send("첫 줄\n둘째 줄")
    sms.send("첫 줄\n둘째 줄")
    assert email.sent == ["첫 줄\n둘째 줄"]
    assert sms.sent == ["첫 줄"]


def test_group_sends_to_every_member():
    email, sms = EmailNotifier("kim@example.com"), SmsNotifier("010-1111-2222")
    NotifierGroup("팀장", [email, sms]).send("회의 취소")
    assert email.sent == ["회의 취소"]
    assert sms.sent == ["회의 취소"]


def test_group_inside_group():
    kim, lee, park = EmailNotifier("kim@example.com"), EmailNotifier("lee@example.com"), SmsNotifier("010-3333-4444")
    backend = NotifierGroup("백엔드", [lee, park])
    team = NotifierGroup("개발팀", [kim, backend])
    team.send("배포 시작")
    assert [kim.sent, lee.sent, park.sent] == [["배포 시작"]] * 3
    assert team.count() == 3


def test_empty_group():
    group = NotifierGroup("빈 그룹")
    group.send("아무도 받지 않는다")
    assert group.count() == 0


def test_group_can_go_where_a_notifier_goes():
    # 발송기 하나를 받도록 만든 코드(11주차의 OrderService 같은)에 그룹을 그대로 넘긴다.
    def notify(notifier: Notifier, message: str) -> int:
        notifier.send(message)
        return notifier.count()

    kim = EmailNotifier("kim@example.com")
    assert notify(NotifierGroup("팀", [kim, NotifierGroup("빈 그룹")]), "안내") == 1
    assert kim.sent == ["안내"]
