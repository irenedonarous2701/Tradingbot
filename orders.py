"""
Order placement logic for Binance Futures Testnet.
Supports MARKET, LIMIT, and STOP_LIMIT (STOP in Binance Futures API).
"""

import logging
from typing import Any, Dict

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.validators import validate_order_params

logger = logging.getLogger(__name__)

# Map our order type names to Binance Futures API type
# STOP_LIMIT -> STOP (stop-limit order: trigger at stopPrice, execute at price)
ORDER_TYPE_MAP = {
    "MARKET": "MARKET",
    "LIMIT": "LIMIT",
    "STOP_LIMIT": "STOP",
}


def place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
    stop_price: str | None = None,
) -> Dict[str, Any]:
    """
    Place a single order on Binance Futures Testnet.
    Validates params, maps order type, then calls futures_create_order.
    Returns the API response dict.
    """
    params = validate_order_params(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    api_type = ORDER_TYPE_MAP[params["order_type"]]
    symbol = params["symbol"]
    side = params["side"]
    quantity = params["quantity"]

    # Build request payload for futures_create_order
    order_params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": api_type,
        "quantity": quantity,
    }

    if api_type == "LIMIT":
        order_params["price"] = params["price"]
        order_params["timeInForce"] = "GTC"

    if api_type == "STOP":
        order_params["price"] = params["price"]
        order_params["stopPrice"] = params["stop_price"]
        order_params["timeInForce"] = "GTC"

    logger.info("API request: futures_create_order %s", order_params)

    try:
        response = client.futures_create_order(**order_params)
        logger.info("API response: %s", response)
        return response
    except BinanceRequestException as e:
        logger.error("Network/request error: %s", e)
        raise
    except BinanceAPIException as e:
        logger.error("Binance API error: status=%s code=%s message=%s", e.status_code, e.code, e.message)
        raise


def format_order_summary(response: Dict[str, Any], order_type: str) -> str:
    """
    Build a human-readable order summary from the API response.
    Handles both immediate response and possible different key names (e.g. avgPrice vs price).
    """
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "0")
    avg_price = response.get("avgPrice") or response.get("price") or "N/A"
    symbol = response.get("symbol", "?")
    side = response.get("side", "?")
    orig_qty = response.get("origQty", "?")

    lines = [
        "---------- Order Summary ----------",
        f"  Symbol:        {symbol}",
        f"  Side:          {side}",
        f"  Type:          {order_type}",
        f"  Quantity:      {orig_qty}",
        "-----------------------------------",
        f"  Order ID:      {order_id}",
        f"  Status:        {status}",
        f"  Executed Qty:  {executed_qty}",
        f"  Avg Price:     {avg_price}",
        "-----------------------------------",
    ]
    return "\n".join(lines)
