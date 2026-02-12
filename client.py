"""
Client wrapper for the trading bot.

In FULL MOCK MODE this module only exposes a factory that returns a
MockBinanceClient and helpers that work with that mock. No real Binance
API or network calls are ever made.
"""

import logging
from typing import Any, Dict

from bot.mock_client import MockBinanceClient

logger = logging.getLogger(__name__)


def create_futures_client(api_key: str = None, api_secret: str = None) -> MockBinanceClient:
    """
    Create and return a Mock Binance Futures client.

    The api_key and api_secret parameters are accepted for API
    compatibility but ignored in mock mode.
    """
    logger.info("Mock Binance Futures client created (no real API connection)")
    return MockBinanceClient()


def get_futures_exchange_info(client: MockBinanceClient) -> Dict[str, Any]:
    """
    Return simulated exchange info via the mock client.
    """
    logger.debug("Fetching mock futures exchange info")
    return client.futures_exchange_info()


def is_valid_futures_symbol(client: MockBinanceClient, symbol: str) -> bool:
    """
    Validate symbol against the mock exchange symbol list.
    """
    try:
        info = get_futures_exchange_info(client)
        for s in info.get("symbols", []):
            if s.get("symbol") == symbol and s.get("status") == "TRADING":
                return True
        return False
    except Exception as e:
        logger.error("Symbol validation failed: %s", str(e))
        return False

