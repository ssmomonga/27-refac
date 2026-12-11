import pytest

from pricing import Item, calc_total


def test_small_order_has_shipping():
    assert calc_total([Item("ノート", 1_000, 3)]) == 3_500

def test_free_shipping_at_threshold():
    assert calc_total([Item("ペン", 2_500, 2)]) == 5_000

def test_large_order_gets_discount():
    assert calc_total([Item("椅子", 20_000, 1)]) == 18_000

def test_negative_quantity_raises():
    with pytest.raises(ValueError):
        calc_total([Item("返品", 1_000, -1)])

def test_discount_applies_at_exact_threshold():
    # 小計ちょうど10,000円 → 10%割引で9,000円、5,000円以上なので送料無料
    assert calc_total([Item("机", 10_000, 1)]) == 9_000

@pytest.mark.parametrize("price, expected", [
    (9_999, 9_999),    # 割引なし、5,000円以上なので送料無料
    (10_000, 9_000),   # ちょうど閾値: 10%割引
    (10_001, 9_001),   # 割引 1,000円（1円未満切り捨て）
])
def test_discount_boundary(price, expected):
    assert calc_total([Item("商品", price, 1)]) == expected

def test_empty_order_is_zero():
    # 商品なし → 0円、送料もかからない
    assert calc_total([]) == 0

def test_zero_price_item_is_zero():
    # 0円の商品 → 小計0円、送料もかからない
    assert calc_total([Item("無料サンプル", 0, 1)]) == 0

def test_negative_price_raises():
    with pytest.raises(ValueError):
        calc_total([Item("値引き", -100, 1)])
