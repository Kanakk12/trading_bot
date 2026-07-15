"""
validators.py
-------------
Validates and normalizes CLI input BEFORE anything is sent to Binance.
Keeps client.py and orders.py free of "is this input garbage?" checks.
"""

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT"}


class ValidationError(Exception):
    """Raised when user input fails validation. Message lists every
    problem found, not just the first one."""
    pass


def validate_order_input(symbol: str, side: str, order_type: str,
                          quantity, price=None):
    errors = []

    # --- symbol ---
    if not symbol or not symbol.strip():
        errors.append("Symbol cannot be empty.")
        symbol = ""
    else:
        symbol = symbol.strip().upper()
        if not symbol.isalnum():
            errors.append(f"Symbol '{symbol}' looks invalid (e.g. use BTCUSDT).")

    # --- side ---
    side = (side or "").strip().upper()
    if side not in VALID_SIDES:
        errors.append(f"Side must be one of {VALID_SIDES}, got '{side}'.")

    # --- order type ---
    order_type = (order_type or "").strip().upper()
    if order_type not in VALID_TYPES:
        errors.append(f"Order type must be one of {VALID_TYPES}, got '{order_type}'.")

    # --- quantity ---
    qty_value = None
    try:
        qty_value = float(quantity)
        if qty_value <= 0:
            errors.append("Quantity must be greater than 0.")
    except (TypeError, ValueError):
        errors.append(f"Quantity must be a number, got '{quantity}'.")

    # --- price (only required for LIMIT) ---
    price_value = None
    if order_type == "LIMIT":
        if price is None or str(price).strip() == "":
            errors.append("Price is required for LIMIT orders.")
        else:
            try:
                price_value = float(price)
                if price_value <= 0:
                    errors.append("Price must be greater than 0.")
            except (TypeError, ValueError):
                errors.append(f"Price must be a number, got '{price}'.")

    if errors:
        raise ValidationError(" | ".join(errors))

    return symbol, side, order_type, qty_value, price_value
