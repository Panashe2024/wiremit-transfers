
"""Fee rules for Wiremit transfers.

Money is handled with Decimal, never float: floats cannot store most cent
values exactly, which causes rounding errors.
"""

from decimal import ROUND_HALF_UP, Decimal

FEE_RATE = Decimal("0.03")  # 3%
MINIMUM_FEE = Decimal("2.00")  # USD
MIN_AMOUNT = Decimal("10.00")  # USD
MAX_AMOUNT = Decimal("1000.00")  # USD
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    """Return the fee: 3% of the amount, at least USD 2.00, rounded to the cent."""
    amount = Decimal(str(amount))

    if amount <= 0:
        raise ValueError("amount must be greater than zero")

    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MINIMUM_FEE)

