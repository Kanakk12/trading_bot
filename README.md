# Simplified Trading Bot — Binance USDT-M Futures Testnet

A small Python CLI app to place **Market** and **Limit** orders (BUY/SELL) on
the Binance Futures Testnet, with input validation, structured code, and
logging of every request/response/error.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py         # talks to Binance API (signing, requests, errors)
    orders.py         # order placement logic (market/limit)
    validators.py     # validates CLI input before anything is sent
    logging_config.py # sets up logging to logs/trading_bot.log
  logs/
    trading_bot.log   # created automatically when you run the app
  cli.py               # CLI entry point — this is the file you RUN
  .env.example          # template for your API keys
  requirements.txt
  README.md
```

---

## 1. Setup Steps (do this once)

### 1.1 Install Python
1. Go to https://www.python.org/downloads/ and install **Python 3.10+**.
2. While installing on Windows, **tick the box "Add Python to PATH"** — important, don't skip it.
3. Check it worked: open VS Code terminal (see step 2 below) and type:
   ```
   python --version
   ```
   It should print something like `Python 3.11.x`.

### 1.2 Install VS Code + Python extension
1. Install VS Code: https://code.visualstudio.com/
2. Open VS Code → Extensions icon (left sidebar) → search **"Python"** (by Microsoft) → Install.

### 1.3 Get Binance Futures Testnet API keys
1. Go to https://testnet.binancefuture.com and log in (you can use GitHub login).
2. Once logged in, look for **"API Key"** on the dashboard — it auto-generates a Testnet API Key and Secret for you.
3. Copy both the **API Key** and **Secret Key** somewhere safe (secret shown only once).
4. This is fake/testnet money, so don't worry, it's not connected to your real Binance account funds.

---

## 2. Open the project in VS Code
1. Extract/copy the `trading_bot` folder anywhere on your PC (e.g. Desktop).
2. Open VS Code → **File → Open Folder** → select the `trading_bot` folder.
3. Open a terminal inside VS Code: **Terminal → New Terminal** (or Ctrl + `).

---

## 3. Create a virtual environment (keeps this project's packages separate)

In the VS Code terminal, run:

```bash
python -m venv venv
```

Activate it:

- **Windows (PowerShell):**
  ```bash
  venv\Scripts\activate
  ```
- **Mac/Linux:**
  ```bash
  source venv/bin/activate
  ```

You'll know it worked because your terminal line will now start with `(venv)`.

> If PowerShell gives a "running scripts is disabled" error, run this once:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` then try activating again.

---

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Add your API keys

1. In the `trading_bot` folder, make a copy of `.env.example` and rename it to `.env`.
2. Open `.env` and paste your keys:
   ```
   BINANCE_API_KEY=your_actual_testnet_key
   BINANCE_API_SECRET=your_actual_testnet_secret
   ```
3. Save the file. (This file is git-ignored, so your keys are never uploaded to GitHub.)

---

## 6. Run it!

Make sure `(venv)` is still showing in your terminal, then:

### Example — Market Order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Example — Limit Order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

You'll see something like:

```
=== Order Request Summary ===
Symbol   : BTCUSDT
Side     : BUY
Type     : MARKET
Quantity : 0.01
==============================

✅ Order placed successfully!

=== Order Response ===
Order ID     : 123456789
Status       : FILLED
Executed Qty : 0.01
Avg Price    : 60123.40
=======================
```

Every request, response and error also gets saved automatically to
`logs/trading_bot.log` — this is your proof of MARKET and LIMIT orders for
submission.

---

## 7. Uploading to GitHub (for submission)

```bash
git init
git add .
git commit -m "Trading bot - Binance Futures Testnet"
```
Then create a new empty repo on https://github.com/new (don't add README there),
copy the commands it shows you (`git remote add origin ...`, `git push`), and run them
in your VS Code terminal.

**Double-check `.env` is NOT in your GitHub repo** (it shouldn't be, since it's in `.gitignore`) —
never upload your API secret publicly.

---

## Assumptions

- Only USDT-M Futures Testnet is targeted (not Spot, not Coin-M).
- `timeInForce` for LIMIT orders defaults to `GTC` (Good-Til-Cancelled) since the task
  didn't ask for a specific value.
- Quantity/price precision (step size, tick size) is not auto-fetched from
  `/fapi/v1/exchangeInfo` — Binance itself will reject the order with a clear error
  if the quantity/price doesn't match the symbol's precision rules, and that error
  is shown to the user and logged.
- A Stop-Limit order type was not added (bonus item) — can be added in `bot/orders.py`
  by extending `place_order()` in `client.py` with `stopPrice`, following the same pattern.

## Error Handling Covered

| Situation | What happens |
|---|---|
| Bad/missing CLI input (e.g. negative quantity, missing price for LIMIT) | Caught by `validators.py`, clear message, nothing sent to Binance |
| Missing API key/secret | Caught before any request is made |
| Binance rejects the order (bad symbol, insufficient balance, etc.) | `BinanceAPIException` — Binance's exact error message is shown and logged |
| No internet / request times out | `BinanceNetworkException` — clear message, logged |
| Anything else unexpected | Caught, printed, and full traceback logged |
