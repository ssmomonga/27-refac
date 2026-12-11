"""注文金額の計算（例）。架空のオンラインショップの料金ルール。"""
from collections.abc import Iterable
from dataclasses import dataclass

DISCOUNT_THRESHOLD = 10_000  # 小計がこの金額以上なら割引
DISCOUNT_PERCENT = 10  # 割引率（%）。1円未満は切り捨て
FREE_SHIPPING_THRESHOLD = 6_000  # 割引後がこの金額以上なら送料無料
SHIPPING_FEE = 500


@dataclass(frozen=True)
class Item:
    name: str
    unit_price: int  # 円（税込）
    quantity: int


def _line_total(item: Item) -> int:
    """明細1行の金額（単価×数量）。"""
    if item.unit_price < 0 or item.quantity < 0:
        raise ValueError(f"負の値は使えません: {item.name}")
    return item.unit_price * item.quantity


def subtotal(items: Iterable[Item]) -> int:
    """全明細の合計金額。負の値を含む明細があれば ValueError。"""
    return sum(_line_total(item) for item in items)


def discount(amount: int) -> int:
    """割引額。

    amount が DISCOUNT_THRESHOLD 円以上なら DISCOUNT_PERCENT % を割り引く。
    1円未満は切り捨て。閾値未満なら 0。
    """
    if amount >= DISCOUNT_THRESHOLD:
        return amount * DISCOUNT_PERCENT // 100
    return 0


def shipping(amount: int) -> int:
    """送料。

    amount が 0 円、または FREE_SHIPPING_THRESHOLD 円以上なら無料（0）。
    それ以外は SHIPPING_FEE 円。
    """
    if amount == 0 or amount >= FREE_SHIPPING_THRESHOLD:
        return 0
    return SHIPPING_FEE


def calc_total(items: Iterable[Item]) -> int:
    """支払総額（割引・送料込み）。

    小計で割引を判定し、送料は割引後の金額で判定する。
    """
    sub_total = subtotal(items)
    discounted = sub_total - discount(sub_total)
    return discounted + shipping(discounted)
