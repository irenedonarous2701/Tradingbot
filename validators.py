"""
Input validation for symbol, quantity, price, and order parameters.
Raises ValueError with clear messages for invalid inputs.
"""

import re
from decimal import Decimal, InvalidOperation

# Order types and sides we support
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}
VALID_SIDES = {"BUY", "SELL"}

# Symbol: alphanumeric, typically like BTCUSDT, ETHUSDT
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{4,20}$")


def validate_symbol(symbol: str) -> str:
    """
    Validate trading pair symbol.
    Returns normalized (uppercase) symbol.
    Raises ValueError if invalid.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol is required and must be a non-empty string.")
    s = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(s):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Use a valid pair like BTCUSDT (4-20 alphanumeric characters)."
        )
    return s


def validate_quantity(quantity: str | float | int) -> str:
    """
    Validate order quantity. Must be positive.
    Returns string representation suitable for API.
    """
    if quantity is None:
        raise ValueError("Quantity is required.")
    try:
        q = Decimal(str(quantity))
    except (InvalidOperation, TypeError):
        raise ValueError(f"Invalid quantity: '{quantity}'. Must be a positive number.")
    if q <= 0:
        raise ValueError("Quantity must be greater than zero.")
    # Strip unnecessary trailing zeros for cleaner API payload
    return str(q.normalize())


def validate_price(price: str | float | int) -> str:
    """
    Validate price. Must be positive.
    Returns string representation suitable for API.
    """
    if price is None:
        raise ValueError("Price is required for LIMIT and STOP_LIMIT orders.")
    try:
        p = Decimal(str(price))
    except (InvalidOperation, TypeError):
        raise ValueError(f"Invalid price: '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValueError("Price must be greater than zero.")
    return str(p.normalize())


def validate_side(side: str) -> str:
    """Validate order side. Returns normalized side (BUY/SELL)."""
    if not side or not isinstance(side, str):
        raise ValueError("Side is required.")
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be BUY or SELL.")
    return s


def validate_order_type(order_type: str) -> str:
    """Validate order type. Returns normalized type."""
    if not order_type or not isinstance(order_type, str):
        raise ValueError("Order type is required.")
    t = order_type.strip().upper().replace("-", "_")
    if t not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return t


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
    stop_price: str | float | None = None,
) -> dict:
    """
    Validate all order parameters and return a normalized dict.
    - MARKET: quantity required; price and stop_price ignored.
    - LIMIT: quantity and price required.
    - STOP_LIMIT: quantity, price, and stop_price required.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)

    if order_type == "MARKET":
        return {
            "symbol": symbol,
            "side": side,
            "order_type": order_type,
            "quantity": quantity,
            "price": None,
            "stop_price": None,
        }

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        return {
            "symbol": symbol,
            "side": side,
            "order_type": order_type,
            "quantity": quantity,
            "price": validate_price(price),
            "stop_price": None,
        }

    if order_type == "STOP_LIMIT":
        if price is None:
            raise ValueError("Price is required for STOP_LIMIT orders.")
        if stop_price is None:
            raise ValueError("Stop price is required for STOP_LIMIT orders.")
        return {
            "symbol": symbol,
            "side": side,
            "order_type": order_type,
            "quantity": quantity,
            "price": validate_price(price),
            "stop_price": validate_price(stop_price),
        }

    raise ValueError(f"Unsupported order type: {order_type}")
