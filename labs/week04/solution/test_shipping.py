"""4주차 실습 1~3 - shipping.py의 테스트(예시 풀이). 자료 버전: 0.3.0

실행: python -m pytest -q test_shipping.py
커버리지: python -m pytest -q --cov=shipping --cov-branch --cov-report=term-missing test_shipping.py
"""
import pytest

from shipping import fees_from_file, shipping_fee


# ---- 실습 1: 준비-실행-검증 구조 ----

def test_basic_fee_for_small_order():
    # 준비(Arrange): 기본 배송비가 붙는 평범한 주문
    order_total, weight_kg, region = 10_000, 1.0, "서울"

    # 실행(Act)
    fee = shipping_fee(order_total, weight_kg, region)

    # 검증(Assert)
    assert fee == 3_000


def test_large_order_ships_free():
    assert shipping_fee(80_000, 1.0, "서울") == 0


def test_remote_region_pays_surcharge_even_when_free():
    assert shipping_fee(80_000, 1.0, "제주") == 3_000


def test_zero_order_total_is_rejected():
    with pytest.raises(ValueError, match="주문 금액"):
        shipping_fee(0, 1.0, "서울")


# ---- 실습 2: 동치 분할과 경계값 ----

@pytest.mark.parametrize(
    ("order_total", "expected"),
    [
        (1, 3_000),  # 가장 작은 정상 금액
        (49_999, 3_000),  # 경계 바로 아래
        (50_000, 0),  # 경계: "이상"이므로 무료
        (50_001, 0),  # 경계 바로 위
    ],
)
def test_free_shipping_boundary(order_total, expected):
    assert shipping_fee(order_total, 1.0, "서울") == expected


@pytest.mark.parametrize(
    ("weight_kg", "expected"),
    [
        (20.0, 3_000),  # 경계: 20kg까지는 추가 요금 없음
        (20.1, 3_500),  # 경계 바로 위: 0.1kg도 1kg으로 올려 센다
        (21.0, 3_500),
        (21.5, 4_000),
        (25.0, 5_500),
    ],
)
def test_heavy_parcel_fee(weight_kg, expected):
    assert shipping_fee(10_000, weight_kg, "서울") == expected


@pytest.mark.parametrize("region", ["제주", "울릉"])
def test_every_remote_region_pays_surcharge(region):
    assert shipping_fee(10_000, 1.0, region) == 6_000


@pytest.mark.parametrize(
    ("order_total", "weight_kg"),
    [(0, 1.0), (-1, 1.0), (10_000, 0.0), (10_000, -0.5)],
)
def test_invalid_input_is_rejected(order_total, weight_kg):
    with pytest.raises(ValueError):
        shipping_fee(order_total, weight_kg, "서울")


# ---- 실습 3: 픽스처와 커버리지 ----

@pytest.fixture
def orders_csv(tmp_path):
    """주문 세 건이 든 CSV 파일을 임시 폴더에 만들고 그 경로를 돌려준다."""
    path = tmp_path / "orders.csv"
    path.write_text(
        "order_total,weight_kg,region\n"
        "10000,1.0,서울\n"
        "80000,1.0,제주\n"
        "10000,21.5,서울\n",
        encoding="utf-8",
    )
    return path


def test_fees_from_file(orders_csv):
    assert fees_from_file(str(orders_csv)) == [3_000, 3_000, 4_000]
