import pytest

from app.fees import calculate_fee


def test_minimum_fee():
    assert calculate_fee(50) == 2.00


from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(
    "amount, expected_fee",
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_expected_results_from_the_brief(amount, expected_fee):
    assert calculate_fee(Decimal(amount)) == Decimal(expected_fee)


def test_fee_is_three_percent_not_thirty():
    assert calculate_fee(Decimal("200.00")) == Decimal("6.00")


def test_minimum_fee_applies_below_66_67():
    assert calculate_fee(Decimal("66.66")) == Decimal("2.00")
    assert calculate_fee(Decimal("67.00")) == Decimal("2.01")


def test_fee_keeps_cents_instead_of_rounding_to_whole_dollars():
    assert calculate_fee(Decimal("150.00")) == Decimal("4.50")


def test_rounds_half_up_to_the_nearest_cent():
    assert calculate_fee(Decimal("101.50")) == Decimal("3.05")


def test_result_always_has_two_decimal_places():
    assert str(calculate_fee(Decimal("10"))) == "2.00"
    assert str(calculate_fee(Decimal("1000"))) == "30.00"


def test_float_input_gives_exact_result():
    assert calculate_fee(66.67) == Decimal("2.00")
    assert calculate_fee(101.5) == Decimal("3.05")


@pytest.mark.parametrize("amount", ["0", "-10.00"])
def test_rejects_zero_and_negative_amounts(amount):
    with pytest.raises(ValueError):
        calculate_fee(Decimal(amount))
