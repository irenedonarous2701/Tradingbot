"""
Mock Binance Futures client used for offline/testing mode.

This class mimics a minimal subset of the python-binance futures client
interface that the rest of the project relies on:

- futures_exchange_info()
- futures_create_order(...)

No real network calls are made. All responses are generated locally and
shaped to look similar to real Binance Futures responses.
"""

import itertools
import logging
import time
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class MockBinanceClient:
    """Lightweight mock of a Binance Futures client."""

    _order_id_counter = itertools.count(1)

    def __init__(self) -> None:
        self._orders: List[Dict[str, Any]] = []
        logger.debug("Initialized MockBinanceClient")

    # ---- Exchange info -------------------------------------------------

    def futures_exchange_info(self) -> Dict[str, Any]:
        """
        Return a simulated exchange info payload with a few common symbols.
        """
        info = {
            "timezone": "UTC",
            "serverTime": int(time.time() * 1000),
            "symbols": [
                {"symbol": "BTCUSDT", "status": "TRADING"},
                {"symbol": "ETHUSDT", "status": "TRADING"},
                {"symbol": "BNBUSDT", "status": "TRADING"},
            ],
        }
        logger.debug("Mock futures_exchange_info returned %d symbols", len(info["symbols"]))
        return info

    # ---- Order placement -----------------------------------------------

    def futures_create_order(self, **params: Any) -> Dict[str, Any]:
        """
        Simulate placing a futures order.

        Parameters accepted (subset of real API):
        - symbol (str)
        - side (str)
        - type (str): MARKET, LIMIT, STOP
        - quantity (str or number)
        - price (optional, for LIMIT/STOP)
        - stopPrice (optional, for STOP)
        - timeInForce (optional)
        """
        symbol = str(params.get("symbol", "")).upper()
        side = str(params.get("side", "")).upper()
        order_type = str(params.get("type", "")).upper()
        quantity = str(params.get("quantity", "0"))
        price = str(params.get("price", "0"))
        stop_price = str(params.get("stopPrice", "0"))

        order_id = next(self._order_id_counter)
        ts = int(time.time() * 1000)

        # Very simple fill simulation:
        if order_type == "MARKET":
            status = "FILLED"
            executed_qty = quantity
            avg_price = price if price != "0" else "100.0"
        else:
            # LIMIT and STOP (stop-limit) start as NEW and unfilled.
            status = "NEW"
            executed_qty = "0"
            avg_price = "0"

        order = {
            "symbol": symbol,
            "orderId": order_id,
            "clientOrderId": f"mock-{order_id}",
            "transactTime": ts,
            "price": price,
            "origQty": quantity,
            "executedQty": executed_qty,
            "status": status,
            "timeInForce": params.get("timeInForce", "GTC"),
            "type": order_type,
            "side": side,
            "stopPrice": stop_price,
            "avgPrice": avg_price,
        }

        self._orders.append(order)
        logger.info("Mock futures_create_order: %s", order)
        return order

