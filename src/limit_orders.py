from bot import BasicBot
from binance.exceptions import BinanceAPIException

class LimitOrder:
    def __init__(self, bot: BasicBot):
        self.bot = bot
        self.logger = bot.logger
    
    def place_order(self, symbol, side, quantity, price, time_in_force='GTC'):
        symbol = symbol.upper()
        side = side.upper()
        
        if side not in ['BUY', 'SELL']:
            self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
            return None
        
        if not self.bot.validate_symbol(symbol):
            return None
        
        if not self.bot.validate_quantity(symbol, quantity):
            return None
        
        if not self.bot.validate_price(symbol, price):
            return None
        
        try:
            self.logger.info(f"Placing LIMIT order: {side} {quantity} {symbol} @ {price}")
            
            order = self.bot.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=str(price)
            )
            
            self.logger.info(f"Order placed successfully: {order['orderId']}")
            return self.bot.format_order_response(order)
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing limit order: {str(e)}")
            return None

def execute(bot, symbol, side, quantity, price, time_in_force='GTC'):
    limit_order = LimitOrder(bot)
    result = limit_order.place_order(symbol, side, quantity, price, time_in_force)
    
    if result:
        print(f"\nLimit Order Placed Successfully:")
        print(f"Order ID: {result['orderId']}")
        print(f"Symbol: {result['symbol']}")
        print(f"Side: {result['side']}")
        print(f"Quantity: {result['quantity']}")
        print(f"Price: {result['price']}")
        print(f"Status: {result['status']}")
    else:
        print("\nFailed to place limit order. Check bot.log for details.")
    
    return result
