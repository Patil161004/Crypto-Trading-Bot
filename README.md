 Binance Futures Trading Bot

CLI bot for placing orders on Binance Futures Testnet. Supports market, limit, stop-limit, OCO, TWAP, and grid orders.

 Quick Start

Install dependencies:
```bash
pip install -r requirements.txt
```

Create a `.env` file:
```
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
TESTNET=True
```

Get your API keys from [testnet.binancefuture.com](https://testnet.binancefuture.com)

Run the bot:
```bash
python src/main.py
```

 Features

Basic Orders:
- Market orders (instant execution)
- Limit orders (execute at specific price)

Advanced Orders:
- Stop-Limit (trigger order when price hits stop)
- OCO (take-profit + stop-loss combo)
- TWAP (split large orders over time)
- Grid (automated buy/sell at multiple levels)

 Structure

```
src/
├── bot.py               Main bot class
├── main.py              CLI interface
├── market_orders.py    
├── limit_orders.py     
└── advanced/
    ├── stop_limit.py   
    ├── oco.py          
    ├── twap.py         
    └── grid.py         
```

 Order Examples

Market Order:
```bash
python src/main.py
 Select option 1, enter BTCUSDT BUY 0.01
```

Limit Order:
```bash
 Select option 2, enter BTCUSDT SELL 0.01 45000
```

Stop-Limit:
```bash
 Select option 3, enter BTCUSDT SELL 0.01 44000 43900
```

OCO:
```bash
 Select option 4, enter BTCUSDT BUY 0.01 46000 43000
```

TWAP:
```bash
 Select option 5, splits order into chunks over time
```

Grid:
```bash
 Select option 6, places orders at different price levels
```

 Logging

Everything gets logged to `bot.log`:
- Order placements
- API responses
- Errors with timestamps

Example log:
```
2025-11-19 10:30:45 - BinanceBot - INFO - Placing MARKET order: BUY 0.01 BTCUSDT
2025-11-19 10:30:46 - BinanceBot - INFO - Order placed successfully: 123456789
```

 Validation

The bot checks:
- Valid trading pairs
- Correct quantity ranges
- Proper price formats
- Sufficient balance

 Troubleshooting

Can't initialize bot?
- Check `.env` has correct API keys
- Make sure you're using testnet credentials

Orders failing?
- Check `bot.log` for error details
- Verify you have testnet balance
- Use correct symbol format (BTCUSDT not BTC-USDT)

Import errors?
- Run `pip install -r requirements.txt`
- Need Python 3.7+

 Notes

- This is for testnet only (no real money)
- All validations happen before orders hit the API
- Errors are caught and logged properly
- Start with small amounts to test

 Order Types Explained

Market - Executes immediately at current price

Limit - Only executes at your specified price or better

Stop-Limit - Waits for stop price, then places limit order

OCO - Places take-profit and stop-loss together. When one hits, the other cancels

TWAP - Breaks big orders into smaller pieces over time to reduce market impact

Grid - Sets up multiple buy/sell orders at different prices for range trading

