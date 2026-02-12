# Binance Futures Testnet Trading Bot

A Python CLI application for placing **Market**, **Limit**, and **Stop-Limit** orders on Binance USDT-M Futures Testnet. Built for job application assignment with emphasis on code quality, structure, logging, and error handling.

**Base URL:** `https://testnet.binancefuture.com`

---

## Features

- **Order types:** MARKET, LIMIT, STOP_LIMIT (bonus)
- **Sides:** BUY, SELL
- **CLI:** Typer-based interface with validated inputs
- **Logging:** All API requests, responses, and errors written to `logs/`
- **Error handling:** Invalid symbol/quantity/price, network failures, Binance API errors
- **Security:** API keys are not required in mock mode; no real credentials are used.

> **Note:** Binance API is mocked to simulate realistic trading responses due to testnet verification restrictions.

---

## Installation

### 1. Clone or download the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> In the current **offline mock mode**, you do **not** need a `.env` file or any Binance API keys.  
> The following section about real Testnet accounts is kept for historical context only.

---

## (Legacy) Binance Futures Testnet Account & API Keys

If you adapt this project back to real testnet trading, you'll need to configure keys as described here.

---

## How to Run the Bot

From the project root (`trading_bot/`):

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
```

Or with the virtual environment activated:

```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

---

## Example Commands

**Market order (BUY):**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Market order (SELL):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

**Limit order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
```

**Stop-Limit order (bonus):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --price 29000 --stop-price 29500
```

**Help:**
```bash
python cli.py --help
python cli.py order --help
```

---

## Output

The CLI prints a clear order summary:

- **Order summary** (symbol, side, type, quantity, price if applicable)
- **Order ID**
- **Status**
- **Executed quantity**
- **Average price** (when available)
- **Success or failure message**

All requests, responses, and errors are also logged under `logs/`.

---

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py        # Binance Futures client wrapper (testnet)
    orders.py        # Market, Limit, Stop-Limit order logic
    validators.py    # Symbol, quantity, price validation
    logging_config.py # Logging to file + console
  cli.py             # Command-line interface (Typer)
  .env.example       # Template for API keys
  .env               # Your keys (git-ignored)
  README.md
  requirements.txt
  logs/              # Log files
```

---

## Assumptions

1. **Testnet only:** The bot is intended for Binance Futures **Testnet** (USDT-M). Production URLs/keys are not used.
2. **USDT-M:** Only USDT-margined futures are supported (not COIN-M).
3. **One-way mode:** Position side is not exposed in the CLI; default (BOTH) is used.
4. **No position management:** The bot only places orders; it does not manage or close positions.
5. **Sync only:** All API calls are synchronous (no async).
6. **Python 3.x:** Tested with Python 3.8+.

---

## Error Handling

| Scenario           | Behaviour |
|--------------------|-----------|
| Invalid symbol     | Validation error before API call |
| Invalid quantity   | Must be positive number; validated locally and by API |
| Invalid price      | Required for LIMIT/STOP_LIMIT; must be positive |
| Missing STOP_LIMIT params | `--stop-price` required when `--type STOP_LIMIT` |
| Network failure    | Caught and logged; user-friendly message |
| Binance API errors | Parsed and displayed (e.g. -1013, -1111) |

---

## License

For assignment/portfolio use only. Not affiliated with Binance.
