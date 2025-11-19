from bot import BasicBot
from binance.exceptions import BinanceAPIException

class MarketOrder:
    def __init__(self, bot: BasicBot):
        self.bot = bot
        self.logger = bot.logger
    
    def place_order(self, symbol, side, quantity):
        symbol = symbol.upper()
        side = side.upper()
        
        if side not in ['BUY', 'SELL']:
            self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
            return None
        
        if not self.bot.validate_symbol(symbol):
            return None
        
        if not self.bot.validate_quantity(symbol, quantity):
            return None
        
        try:
            self.logger.info(f"Placing MARKET order: {side} {quantity} {symbol}")
            
            order = self.bot.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )
            
            self.logger.info(f"Order placed successfully: {order['orderId']}")
            return self.bot.format_order_response(order)
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing market order: {str(e)}")
            return None

def execute(bot, symbol, side, quantity):
    market_order = MarketOrder(bot)
    result = market_order.place_order(symbol, side, quantity)
    
    if result:
        print(f"\nMarket Order Executed Successfully:")
        print(f"Order ID: {result['orderId']}")
        print(f"Symbol: {result['symbol']}")
        print(f"Side: {result['side']}")
        print(f"Quantity: {result['quantity']}")
        print(f"Status: {result['status']}")
        print(f"Executed Quantity: {result['executed_qty']}")
    else:
        print("\nFailed to execute market order. Check bot.log for details.")
    
    return result
