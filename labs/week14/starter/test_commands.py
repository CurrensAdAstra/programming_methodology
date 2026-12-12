"""실습 4: 커맨드와 되돌리기. 자료 버전: 0.3.0"""
import pytest

from catalog import AdjustStock, Catalog, ChangePrice, History, Item, MacroCommand, StopSale


@pytest.fixture
def catalog():
    return Catalog([Item("B-001", "실용주의 프로그래머", price=30_000, stock=5)])


def item_state(catalog):
    item = catalog.get("B-001")
    return item.price, item.stock, item.on_sale


def test_change_price_and_undo(catalog):
    history = History()
    history.run(ChangePrice(catalog, "B-001", 27_000))
    assert item_state(catalog) == (27_000, 5, True)
    assert history.undo() == "가격 변경 B-001 27,000원"
    assert item_state(catalog) == (30_000, 5, True)


def test_adjust_stock_and_undo(catalog):
    history = History()
    history.run(AdjustStock(catalog, "B-001", -2))
    assert item_state(catalog) == (30_000, 3, True)
    history.undo()
    assert item_state(catalog) == (30_000, 5, True)


def test_stop_sale_undo_restores_previous_value(catalog):
    history = History()
    history.run(StopSale(catalog, "B-001"))
    history.run(StopSale(catalog, "B-001"))  # 이미 멈춘 것을 또 멈춘다
    history.undo()
    assert item_state(catalog) == (30_000, 5, False)  # 두 번째를 되돌려도 여전히 멈춤
    history.undo()
    assert item_state(catalog) == (30_000, 5, True)


def test_undo_goes_backwards(catalog):
    history = History()
    history.run(ChangePrice(catalog, "B-001", 27_000))
    history.run(ChangePrice(catalog, "B-001", 25_000))
    history.undo()
    assert item_state(catalog)[0] == 27_000
    history.undo()
    assert item_state(catalog)[0] == 30_000


def test_failed_command_changes_nothing_and_is_not_recorded(catalog):
    history = History()
    with pytest.raises(ValueError):
        history.run(AdjustStock(catalog, "B-001", -6))
    assert item_state(catalog) == (30_000, 5, True)
    assert history.log() == []


def test_log_lists_what_was_done(catalog):
    history = History()
    history.run(ChangePrice(catalog, "B-001", 27_000))
    history.run(AdjustStock(catalog, "B-001", 10))
    assert history.log() == ["가격 변경 B-001 27,000원", "재고 조정 B-001 +10"]


def test_undo_with_empty_history():
    with pytest.raises(IndexError):
        History().undo()


def test_macro_runs_and_undoes_as_one(catalog):
    history = History()
    clearance = MacroCommand("재고 정리", [ChangePrice(catalog, "B-001", 15_000), StopSale(catalog, "B-001")])
    history.run(clearance)
    assert item_state(catalog) == (15_000, 5, False)
    assert history.undo() == "재고 정리(2개 작업)"
    assert item_state(catalog) == (30_000, 5, True)


def test_macro_rolls_back_when_a_step_fails(catalog):
    broken = MacroCommand("잘못된 묶음", [ChangePrice(catalog, "B-001", 15_000), AdjustStock(catalog, "B-001", -99)])
    with pytest.raises(ValueError):
        History().run(broken)
    assert item_state(catalog) == (30_000, 5, True)
