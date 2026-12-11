"""リファクタリング前の振る舞いを固定するテスト（characterization test）。

ここに書いた期待値は「仕様として正しい値」ではなく「今の pricing.py が返す値」。
リファクタリング中にこのテストが落ちたら、振る舞いが変わったということ。
"""
import dataclasses

import pytest

import pricing
from pricing import Item, calc_total, discount, shipping, subtotal


# --- 定数 -------------------------------------------------------------------

def test_constants():
    assert pricing.DISCOUNT_THRESHOLD == 10_000
    assert pricing.DISCOUNT_PERCENT == 10
    assert pricing.FREE_SHIPPING_THRESHOLD == 6_000
    assert pricing.SHIPPING_FEE == 500


# --- Item -------------------------------------------------------------------

def test_item_is_frozen():
    item = Item("ノート", 1_000, 1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        item.quantity = 2


def test_item_equality_by_value():
    assert Item("ノート", 1_000, 1) == Item("ノート", 1_000, 1)


# --- subtotal ---------------------------------------------------------------

def test_subtotal_sums_multiple_items():
    items = [Item("ノート", 300, 2), Item("ペン", 150, 3), Item("消しゴム", 80, 1)]
    assert subtotal(items) == 1_130


def test_subtotal_empty_is_zero():
    assert subtotal([]) == 0


def test_subtotal_zero_quantity():
    assert subtotal([Item("ノート", 1_000, 0)]) == 0


def test_subtotal_error_message_contains_item_name():
    with pytest.raises(ValueError, match="負の値は使えません: 返品"):
        subtotal([Item("返品", 1_000, -1)])


def test_subtotal_negative_quantity_raises_even_if_price_is_zero():
    # 積は0になるが、負の値チェックで弾かれる
    with pytest.raises(ValueError):
        subtotal([Item("無料品", 0, -1)])


def test_subtotal_negative_item_raises_even_if_total_would_be_positive():
    items = [Item("ノート", 1_000, 5), Item("値引き", 100, -1)]
    with pytest.raises(ValueError, match="値引き"):
        subtotal(items)


def test_subtotal_reports_first_negative_item():
    items = [Item("A", -1, 1), Item("B", 1, -1)]
    with pytest.raises(ValueError, match="A"):
        subtotal(items)


# --- discount ---------------------------------------------------------------

@pytest.mark.parametrize("amount, expected", [
    (0, 0),
    (9_999, 0),
    (10_000, 1_000),
    (10_009, 1_000),   # 1,000.9 → 切り捨て
    (10_010, 1_001),
    (123_456, 12_345),
])
def test_discount(amount, expected):
    assert discount(amount) == expected


# --- shipping ---------------------------------------------------------------

@pytest.mark.parametrize("amount, expected", [
    (0, 0),
    (1, 500),
    (5_999, 500),
    (6_000, 0),
    (9_000, 0),
])
def test_shipping(amount, expected):
    assert shipping(amount) == expected


# --- calc_total -------------------------------------------------------------

@pytest.mark.parametrize("price, expected", [
    (1, 501),
    (5_999, 6_499),     # 送料無料の1円手前
    (6_000, 6_000),
    (10_009, 9_009),    # 割引 1,000.9 → 1,000
    (10_010, 9_009),    # 割引 1,001
    (100_000, 90_000),
])
def test_calc_total_single_item(price, expected):
    assert calc_total([Item("商品", price, 1)]) == expected


def test_calc_total_multiple_items_discount_on_subtotal():
    # 各商品は閾値未満でも、小計で割引判定される
    items = [Item("A", 6_000, 1), Item("B", 4_000, 1)]
    assert calc_total(items) == 9_000


def test_calc_total_quantity_multiplies():
    assert calc_total([Item("ノート", 2_000, 5)]) == 9_000


def test_calc_total_zero_quantity_has_no_shipping():
    assert calc_total([Item("ノート", 1_000, 0)]) == 0


def test_calc_total_accepts_generator():
    # items は1回しか走査されないので、ジェネレータも渡せる
    items = (Item("ノート", 1_000, n) for n in (1, 2))
    assert calc_total(items) == 3_500


def test_calc_total_returns_int():
    assert type(calc_total([Item("ノート", 1_000, 3)])) is int
    assert type(calc_total([Item("椅子", 20_000, 1)])) is int
