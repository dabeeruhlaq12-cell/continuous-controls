"""Indian-style number formatting (lakh and crore grouping)."""

from __future__ import annotations


def format_inr(amount: float, decimals: int = 2, symbol: bool = True) -> str:
    negative = amount < 0
    whole, _, frac = f"{abs(amount):.{decimals}f}".partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups: list[str] = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join([*groups, tail])
    text = f"{whole}.{frac}" if decimals else whole
    sign = "₹" if symbol else ""
    return f"-{sign}{text}" if negative else f"{sign}{text}"
