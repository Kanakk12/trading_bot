"""
cli.py
------
Command-line entry point. Run this file to place an order.

Example (Market order):
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Example (Limit order):
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient, BinanceAPIException, BinanceNetworkException
from bot.logging_config import setup_logging
from bot.orders import OrderService
from bot.validators import validate_order_input, ValidationError

load_dotenv()  # reads BINANCE_API_KEY / BINANCE_API_SECRET from a .env file if present


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simplified Trading Bot — Binance USDT-M Futures Testnet"
    )
    parser.add_argument("--symbol", required=True, help="e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, help="Required only for LIMIT orders")
    parser.add_argument("--api-key", default=os.getenv("BINANCE_API_KEY"),
                         help="Defaults to BINANCE_API_KEY env var")
    parser.add_argument("--api-secret", default=os.getenv("BINANCE_API_SECRET"),
                         help="Defaults to BINANCE_API_SECRET env var")
    return parser


def main():
    logger = setup_logging()
    args = build_parser().parse_args()

    # 1. Validate input
    try:
        symbol, side, order_type, quantity, price = validate_order_input(
            args.symbol, args.side, args.order_type, args.quantity, args.price
        )
    except ValidationError as e:
        print(f"\n❌ Invalid input: {e}\n")
        logger.error(f"Validation failed: {e}")
        sys.exit(1)

    # 2. Check credentials
    if not args.api_key or not args.api_secret:
        print(
            "\n❌ Missing API credentials.\n"
            "Set BINANCE_API_KEY and BINANCE_API_SECRET in a .env file, "
            "or pass --api-key and --api-secret.\n"
        )
        sys.exit(1)

    # 3. Print order request summary
    print("\n=== Order Request Summary ===")
    print(f"Symbol   : {symbol}")
    print(f"Side     : {side}")
    print(f"Type     : {order_type}")
    print(f"Quantity : {quantity}")
    if order_type == "LIMIT":
        print(f"Price    : {price}")
    print("==============================\n")

    # 4. Place the order
    try:
        client = BinanceFuturesClient(args.api_key, args.api_secret)
        order_service = OrderService(client)

        if order_type == "MARKET":
            response = order_service.place_market_order(symbol, side, quantity)
        else:
            response = order_service.place_limit_order(symbol, side, quantity, price)

        print("✅ Order placed successfully!\n")
        print("=== Order Response ===")
        print(f"Order ID     : {response.get('orderId')}")
        print(f"Status       : {response.get('status')}")
        print(f"Executed Qty : {response.get('executedQty')}")
        if response.get("avgPrice") not in (None, "0", "0.00"):
            print(f"Avg Price    : {response.get('avgPrice')}")
        print("=======================\n")
        logger.info(f"Order placed successfully: {response}")

    except ValueError as e:
        # e.g. BinanceFuturesClient raised this because key/secret were empty
        print(f"\n❌ Configuration error: {e}\n")
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    except BinanceAPIException as e:
        print(f"\n❌ Order failed — Binance rejected the request:\n{e}\n")
        logger.error(f"API error: {e}")
        sys.exit(1)
    except BinanceNetworkException as e:
        print(f"\n❌ Order failed — network problem:\n{e}\n")
        logger.error(f"Network error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        logger.exception("Unexpected error while placing order")
        sys.exit(1)


if __name__ == "__main__":
    main()
