#!/usr/bin/env python3
"""
CLI for Binance Futures Trading Bot (Mock Mode).
Place MARKET, LIMIT, and STOP_LIMIT orders via command line using a mocked
Binance client. No real API calls or credentials are required.
"""

import sys
from typing import Optional

import typer

from bot import (
    create_futures_client,
    is_valid_futures_symbol,
    setup_logging,
    place_order,
    format_order_summary,
)
from binance.exceptions import BinanceAPIException, BinanceRequestException

# CLI app
app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Trading Bot (mocked) — Place MARKET, LIMIT, and STOP_LIMIT orders.",
    add_completion=False,
)


@app.command("order")
def place_order_command(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading pair (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", help="BUY or SELL"),
    type: str = typer.Option(..., "--type", "-t", help="Order type: MARKET, LIMIT, or STOP_LIMIT"),
    quantity: str = typer.Option(..., "--quantity", "-q", help="Order quantity (e.g. 0.01)"),
    price: Optional[str] = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT and STOP_LIMIT)"),
    stop_price: Optional[str] = typer.Option(None, "--stop-price", help="Trigger price (required for STOP_LIMIT)"),
):
    """
    Place an order on the mocked Binance Futures environment.
    Examples:
      python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
      python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
      python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --price 29000 --stop-price 29500
    """
    setup_logging()
    logger = __import__("logging").getLogger(__name__)

    # In mock mode we do not use real API keys.
    api_key = None
    api_secret = None
    client = create_futures_client(api_key, api_secret)

    # Validate symbol using the mock exchange info (no network calls).
    try:
        if not is_valid_futures_symbol(client, symbol.upper()):
            print(f"Error: Symbol '{symbol}' is not valid or not trading on Futures Testnet.", file=sys.stderr)
            raise typer.Exit(1)
    except (BinanceAPIException, BinanceRequestException) as e:
        print(f"Error: Could not verify symbol (network or API): {e}", file=sys.stderr)
        raise typer.Exit(1)

    try:
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValueError as e:
        print(f"Validation error: {e}", file=sys.stderr)
        logger.exception("Validation error")
        raise typer.Exit(1)
    except BinanceRequestException as e:
        print(f"Network error: {e}", file=sys.stderr)
        logger.exception("Network error")
        raise typer.Exit(1)
    except BinanceAPIException as e:
        print(f"Binance API error [{e.code}]: {e.message}", file=sys.stderr)
        logger.exception("Binance API error")
        raise typer.Exit(1)

    summary = format_order_summary(response, type)
    print(summary)
    print("Result: Success — Order placed.")
    return


# Allow running as: python cli.py --symbol ... (single main command)
@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    symbol: Optional[str] = typer.Option(None, "--symbol", "-s"),
    side: Optional[str] = typer.Option(None, "--side"),
    type: Optional[str] = typer.Option(None, "--type", "-t"),
    quantity: Optional[str] = typer.Option(None, "--quantity", "-q"),
    price: Optional[str] = typer.Option(None, "--price", "-p"),
    stop_price: Optional[str] = typer.Option(None, "--stop-price"),
):
    """
    Binance Futures Testnet Trading Bot.
    Use: python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
    Or:  python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
    """
    if ctx.invoked_subcommand is not None:
        return
    # No subcommand: treat as order with optional args
    if symbol is None or side is None or type is None or quantity is None:
        print("Usage: python cli.py order --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP_LIMIT --quantity QTY [--price PRICE] [--stop-price STOP_PRICE]", file=sys.stderr)
        print("Or:    python cli.py --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP_LIMIT --quantity QTY [--price PRICE] [--stop-price STOP_PRICE]", file=sys.stderr)
        raise typer.Exit(1)
    ctx.invoke(place_order_command, symbol=symbol, side=side, type=type, quantity=quantity, price=price, stop_price=stop_price)


if __name__ == "__main__":
    app()
