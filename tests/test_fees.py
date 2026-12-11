import pytest

from app.fees import calculate_fee


def test_minimum_fee():
    assert calculate_fee(50) == 2.00


def test_percentage_fee():
    assert calculate_fee(100) == 3.00


def test_large_transfer_fee():
    assert calculate_fee(500) == 15.00


def test_zero_amount_is_rejected():
    with pytest.raises(ValueError):
        calculate_fee(0)