
def calculate_fee(amount: float) -> float:
    """
    Calculate the Wiremit transfer fee.

    The fee is 3% of the transfer amount,
    with a minimum charge of $2.
    """
    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero")

    fee = amount * 0.03

    return round(max(fee, 2.00), 2)
