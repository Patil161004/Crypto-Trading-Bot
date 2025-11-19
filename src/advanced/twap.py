import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
from bot import BasicBot
from binance.exceptions import BinanceAPIException

class TWAPOrder:
    def __init__(self, bot: BasicBot):
        self.bot = bot
        self.logger = bot.logger
    
    def place_order(self, symbol, side, total_quantity, num_orders, interval_seconds):
        symbol = symbol.upper()
        side = side.upper()
        
        if side not in ['BUY', 'SELL']:
            self.logger.error(f"Invalid side: {side}. Must be BUY or SELL")
            return None
        
        if not self.bot.validate_symbol(symbol):
            return None
        
        if num_orders <= 0:
            self.logger.error(f"Number of orders must be positive: {num_orders}")
            return None
        
        if interval_seconds <= 0:
            self.logger.error(f"Interval must be positive: {interval_seconds}")
            return None
        
        quantity_per_order = float(total_quantity) / num_orders
        
        if not self.bot.validate_quantity(symbol, quantity_per_order):
            return None
        
        try:
            self.logger.info(f"Starting TWAP order: {side} {total_quantity} {symbol}")
            self.logger.info(f"Split into {num_orders} orders of {quantity_per_order} each")
            self.logger.info(f"Interval: {interval_seconds} seconds")
            
            orders = []
            
            for i in range(num_orders):
                self.logger.info(f"Placing TWAP order {i+1}/{num_orders}")
                
                order = self.bot.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='MARKET',
                    quantity=quantity_per_order
                )
                
                orders.append(self.bot.format_order_response(order))
                self.logger.info(f"Order {i+1} placed: {order['orderId']}")
                
                if i < num_orders - 1:
                    time.sleep(interval_seconds)
            
            self.logger.info(f"TWAP order completed: {len(orders)} orders executed")
            return orders
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error executing TWAP order: {str(e)}")
            return None

def execute(bot, symbol, side, total_quantity, num_orders, interval_seconds):
    twap_order = TWAPOrder(bot)
    result = twap_order.place_order(symbol, side, total_quantity, num_orders, interval_seconds)
    
    if result:
        print(f"\nTWAP Order Executed Successfully:")
        print(f"Total Orders: {len(result)}")
        print(f"Symbol: {result[0]['symbol']}")
        print(f"Side: {result[0]['side']}")
        print(f"Total Quantity: {sum(float(order['quantity']) for order in result)}")
        print(f"\nOrder Details:")
        for i, order in enumerate(result, 1):
            print(f"  {i}. Order ID: {order['orderId']}, Qty: {order['quantity']}, Status: {order['status']}")
    else:
        print("\nFailed to execute TWAP order. Check bot.log for details.")
    
    return result
