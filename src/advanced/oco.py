import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot import BasicBot
from binance.exceptions import BinanceAPIException

class OCOOrder:
    def __init__(self, bot: BasicBot):
        self.bot = bot
        self.logger = bot.logger
    
    def place_order(self, symbol, side, quantity, take_profit_price, stop_loss_price, stop_limit_price=None):
        symbol = symbol.upper()
        side = side.upper()
        
        if side not in ['BUY', 'SELL']:
            self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
            return None
        
        if not self.bot.validate_symbol(symbol):
            return None
        
        if not self.bot.validate_quantity(symbol, quantity):
            return None
        
        if not self.bot.validate_price(symbol, take_profit_price):
            return None
        
        if not self.bot.validate_price(symbol, stop_loss_price):
            return None
        
        if stop_limit_price is None:
            stop_limit_price = stop_loss_price * 0.99 if side == 'SELL' else stop_loss_price * 1.01
        
        try:
            opposite_side = 'SELL' if side == 'BUY' else 'BUY'
            
            self.logger.info(f"Placing OCO order: {opposite_side} {quantity} {symbol}")
            self.logger.info(f"Take Profit: {take_profit_price}, Stop Loss: {stop_loss_price}")
            
            take_profit_order = self.bot.client.futures_create_order(
                symbol=symbol,
                side=opposite_side,
                type='LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=str(take_profit_price)
            )
            
            self.logger.info(f"Take-profit order placed: {take_profit_order['orderId']}")
            
            stop_loss_order = self.bot.client.futures_create_order(
                symbol=symbol,
                side=opposite_side,
                type='STOP',
                timeInForce='GTC',
                quantity=quantity,
                price=str(stop_limit_price),
                stopPrice=str(stop_loss_price)
            )
            
            self.logger.info(f"Stop-loss order placed: {stop_loss_order['orderId']}")
            
            return {
                'take_profit': self.bot.format_order_response(take_profit_order),
                'stop_loss': self.bot.format_order_response(stop_loss_order)
            }
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing OCO order: {str(e)}")
            return None

def execute(bot, symbol, side, quantity, take_profit_price, stop_loss_price, stop_limit_price=None):
    oco_order = OCOOrder(bot)
    result = oco_order.place_order(symbol, side, quantity, take_profit_price, stop_loss_price, stop_limit_price)
    
    if result:
        print(f"\nOCO Order Placed Successfully:")
        print(f"\nTake-Profit Order:")
        print(f"  Order ID: {result['take_profit']['orderId']}")
        print(f"  Price: {result['take_profit']['price']}")
        print(f"\nStop-Loss Order:")
        print(f"  Order ID: {result['stop_loss']['orderId']}")
        print(f"  Stop Price: {stop_loss_price}")
        print(f"  Limit Price: {stop_limit_price or 'Auto-calculated'}")
    else:
        print("\nFailed to place OCO order. Check bot.log for details.")
    
    return result
