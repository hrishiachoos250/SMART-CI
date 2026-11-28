def apply_discount(price, percent):
    """Return the price after applying a percentage discount.

    percent must be between 0 and 100 (inclusive), otherwise ValueError.
    Result is rounded to 2 decimals.
    """
    if not 0 <= percent <= 100:
        raise ValueError('percent must be between 0 and 100')
    return round(price * (1 - percent / 100), 2)


def add_tax(price, rate=0.18):
    """Return the price with tax (default 18%) added, rounded to 2 decimals."""
    return round(price * (1 + rate), 2)
