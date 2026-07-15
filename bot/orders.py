"""
orders.py
---------
Order placement logic, sitting between the CLI and the raw API client.
This is where you'd add TWAP/OCO/Stop-Limit style order types later
without touching client.py or cli.py.
"""

import logging

from bot.client import BinanceFuturesClient

logger = logging.getLogger("trading_bot")


class OrderService:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_market_order(self, symbol: str, side: str, quantity: float):
        logger.info(f"Placing MARKET order | {side} {quantity} {symbol}")
        return self.client.place_order(
            symbol=symbol, side=side, order_type="MARKET", quantity=quantity
        )

    def place_limit_order(self, symbol: str, side: str, quantity: float,
                           price: float, time_in_force: str = "GTC"):
        logger.info(f"Placing LIMIT order | {side} {quantity} {symbol} @ {price}")
        return self.client.place_order(
            symbol=symbol, side=side, order_type="LIMIT",
            quantity=quantity, price=price, time_in_force=time_in_force,
        )
