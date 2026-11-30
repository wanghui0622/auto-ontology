"""Pricing and phone rules for the Wutong Coffee business database."""

from __future__ import annotations

from decimal import Decimal

import pytest

from wutong_coffee.pricing import (
    RESERVED_PHONE_COUNT,
    format_mobile,
    order_paid_amount,
    settlement_amounts,
)


def test_reserved_phones_are_stable_e164() -> None:
    first = format_mobile(1)
    last = format_mobile(RESERVED_PHONE_COUNT)
    assert first == "+8613900000001"
    assert last == "+8613900000080"
    assert format_mobile(1) == first


def test_later_phones_stay_on_the_same_pattern() -> None:
    phone = format_mobile(RESERVED_PHONE_COUNT + 1)
    assert phone == "+8613800000081"
    assert phone.startswith("+861")
    assert len(phone) == 14


def test_format_mobile_rejects_non_positive_index() -> None:
    with pytest.raises(ValueError):
        format_mobile(0)


def test_cancelled_order_collects_nothing() -> None:
    assert order_paid_amount(
        list_amount=Decimal("36.00"),
        discount_amount=Decimal("6.00"),
        cancelled=True,
    ) == Decimal("0.00")


def test_paid_amount_is_list_minus_discount() -> None:
    assert order_paid_amount(
        list_amount=Decimal("36.00"),
        discount_amount=Decimal("6.00"),
        cancelled=False,
    ) == Decimal("30.00")


def test_settlement_keeps_commission_out_of_the_net() -> None:
    gross, commission, net = settlement_amounts(Decimal("100.00"), Decimal("0.18"))
    assert gross == Decimal("100.00")
    assert commission == Decimal("18.00")
    assert net == Decimal("82.00")
    assert net != gross
