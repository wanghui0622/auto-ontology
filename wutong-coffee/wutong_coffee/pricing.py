"""Money and phone rules shared by the seed generator and the tests."""

from __future__ import annotations

from decimal import Decimal

MONEY = Decimal("0.01")
RESERVED_PHONE_COUNT = 80


def format_mobile(index: int) -> str:
    """Return the stable E.164 mobile for member index, starting at 1.

    Indexes 1..80 are the reserved overlap band ``+8613900000001`` through
    ``+8613900000080``. Later indexes use the ``+86138`` band. StarSea players
    do not have this column yet; a future bridge should copy this format.
    """
    if index < 1:
        raise ValueError("mobile index starts at 1")
    if index <= RESERVED_PHONE_COUNT:
        national = 13_900_000_000 + index
    else:
        national = 13_800_000_000 + index
    phone = f"+86{national}"
    if len(phone) != 14:
        raise ValueError(f"mobile {phone} is not 11 national digits")
    return phone


def order_paid_amount(
    *,
    list_amount: Decimal,
    discount_amount: Decimal,
    cancelled: bool,
) -> Decimal:
    """Customer checkout amount. A cancelled order collects nothing."""
    list_amount = Decimal(list_amount).quantize(MONEY)
    discount_amount = Decimal(discount_amount).quantize(MONEY)
    if list_amount < 0 or discount_amount < 0:
        raise ValueError("amounts must be non-negative")
    if discount_amount > list_amount:
        raise ValueError("discount exceeds list amount")
    if cancelled:
        return Decimal("0.00")
    return list_amount - discount_amount


def settlement_amounts(
    gross: Decimal, commission_rate: Decimal
) -> tuple[Decimal, Decimal, Decimal]:
    """Split a delivery gross into commission and the net owed to the store."""
    gross = Decimal(gross).quantize(MONEY)
    rate = Decimal(commission_rate)
    if gross < 0 or rate < 0 or rate > 1:
        raise ValueError("invalid settlement inputs")
    commission = (gross * rate).quantize(MONEY)
    net = (gross - commission).quantize(MONEY)
    return gross, commission, net
