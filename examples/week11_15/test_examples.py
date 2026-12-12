import unittest

case = unittest.TestCase()

from week11 import MemoryNotifier, MemoryRepository, Order, place
from week12 import RequestConfig, make_writer
from week13 import adapt_temperature, cache_one_arg
from week14 import Counter, EventBus, total, transition
from week15 import order_total, ten_percent


def test_order_and_failed_save():
    repo, notifier = MemoryRepository(), MemoryNotifier()
    assert place(Order((100, 200)), repo, notifier) == 300
    assert repo.records == [(Order((100, 200)), 300)]
    assert notifier.messages == [300]
    class BrokenRepo:
        def save(self, order, total):
            raise OSError('저장 실패')
    notifier.messages.clear()
    with case.assertRaises(OSError):
        place(Order((100,)), BrokenRepo(), notifier)
    assert notifier.messages == []


def test_factory_and_configuration():
    assert make_writer('html').write('<hi>') == '<p>&lt;hi&gt;</p>'
    assert make_writer('text').write('hi') == 'hi'
    with case.assertRaises(ValueError):
        make_writer('pdf')
    with case.assertRaises(ValueError):
        RequestConfig('https://example.com', 0)


def test_adapter_and_decorator():
    assert adapt_temperature({'fahrenheit': 212}) == 100
    with case.assertRaises(ValueError):
        adapt_temperature({})
    calls = []
    @cache_one_arg
    def double(value):
        calls.append(value)
        return value * 2
    assert double(2) == double(2) == 4
    assert calls == [2]
    assert double.__name__ == 'double'


def test_state_observer_command_and_strategy():
    assert total(100, lambda x: x * 9 // 10) == 90
    assert transition('draft', 'submit') == 'submitted'
    with case.assertRaises(ValueError):
        transition('draft', 'approve')
    bus, received = EventBus(), []
    bus.listeners.append(received.append)
    bus.publish('submitted')
    assert received == ['submitted']
    counter = Counter()
    counter.add(5)
    counter.add(2)
    counter.undo()
    assert counter.value == 5


def test_refactoring_contract():
    assert order_total([100, 200], ten_percent) == 270
    with case.assertRaises(ValueError):
        order_total([], ten_percent)
    with case.assertRaises(ValueError):
        order_total([100], lambda x: x + 1)


if __name__ == "__main__":
    for name, test in sorted(globals().copy().items()):
        if name.startswith("test_") and callable(test):
            test()
            print(f"PASS {name}")
