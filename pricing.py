"""注文金額の計算（例）。架空のオンラインショップの料金ルール。"""
from dataclasses import dataclass

DISCOUNT_THRESHOLD = 10_000  # 小計がこの金額以上なら割引
DISCOUNT_PERCENT = 10  # 割引率（%）。1円未満は切り捨て
FREE_SHIPPING_THRESHOLD = 5_000  # 割引後がこの金額以上なら送料無料
SHIPPING_FEE = 500


@dataclass(frozen=True)
class Item:
    name: str
    unit_price: int  # 円（税込）
    quantity: int


def subtotal(items):
    total = 0
    for item in items:
        if item.unit_price < 0 or item.quantity < 0:
            raise ValueError(f"負の値は使えません: {item.name}")
        total += item.unit_price * item.quantity
    return total


def discount(amount):
    if amount >= DISCOUNT_THRESHOLD:
        return amount * DISCOUNT_PERCENT // 100
    return 0


def shipping(amount):
    if amount == 0 or amount >= FREE_SHIPPING_THRESHOLD:
        return 0
    return SHIPPING_FEE


def calc_total(items):
    sub = subtotal(items)
    after = sub - discount(sub)
    return after + shipping(after)
