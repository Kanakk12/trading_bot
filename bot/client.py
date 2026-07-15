"""
client.py
---------
Thin wrapper around the Binance Futures Testnet REST API.
Handles request signing, sending requests, and turning bad responses
into clear exceptions. This is the ONLY file that talks to the network.
"""

import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIException(Exception):
    """Raised when Binance responds with an error (bad symbol, insufficient
    balance, invalid API key, etc). The message contains Binance's own
    error text so it's easy to see what went wrong."""
    pass


class BinanceNetworkException(Exception):
    """Raised when the request never reached Binance at all
    (no internet, DNS failure, timeout, etc)."""
    pass


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        if not api_key or not api_secret:
            raise ValueError("API key and API secret are required.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, params: dict) -> dict:
        """Attaches timestamp + recvWindow, then HMAC-SHA256 signs the
        query string using the API secret (required for every order call)."""
        params["timestamp"] = int(time.time() * 1000)
        params.setdefault("recvWindow", 5000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: dict = None, signed: bool = False):
        params = params or {}
        url = self.base_url + endpoint

        if signed:
            params = self._sign(params)

        # Never log the signature/secret
        safe_params = {k: v for k, v in params.items() if k != "signature"}
        logger.info(f"REQUEST  -> {method} {endpoint} | params={safe_params}")

        try:
            response = self.session.request(method, url, params=params, timeout=10)
        except requests.exceptions.RequestException as e:
            logger.error(f"NETWORK ERROR -> {method} {endpoint} | {e}")
            raise BinanceNetworkException(f"Could not reach Binance Testnet: {e}") from e

        logger.info(f"RESPONSE <- {response.status_code} | {response.text}")

        if not response.ok:
            logger.error(f"API ERROR <- {response.status_code} | {response.text}")
            raise BinanceAPIException(f"HTTP {response.status_code}: {response.text}")

        return response.json()

    def ping(self):
        """Simple connectivity check (unsigned)."""
        return self._request("GET", "/fapi/v1/ping")

    def place_order(self, symbol: str, side: str, order_type: str,
                     quantity: float, price: float = None,
                     time_in_force: str = "GTC"):
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
