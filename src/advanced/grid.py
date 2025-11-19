import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot import BasicBot
from binance.exceptions import BinanceAPIException

class GridOrder:
    def __init__(self, bot: BasicBot):
        self.bot = bot
        self.logger = bot.logger
    
    def place_order(self, symbol, lower_price, upper_price, num_grids, quantity_per_grid):
        symbol = symbol.upper()
        
        if not self.bot.validate_symbol(symbol):
            return None
        
        if lower_price >= upper_price:
            self.logger.error(f"Lower price must be less than upper price")
            return None
        
        if num_grids < 2:
            self.logger.error(f"Number of grids must be at least 2")
            return None
        
        if not self.bot.validate_quantity(symbol, quantity_per_grid):
            return None
        
        try:
            price_step = (upper_price - lower_price) / (num_grids - 1)
            
            self.logger.info(f"Placing Grid orders for {symbol}")
            self.logger.info(f"Range: {lower_price} to {upper_price}")
            self.logger.info(f"Grids: {num_grids}, Quantity per grid: {quantity_per_grid}")
            
            buy_orders = []
            sell_orders = []
            
            current_price = self.bot.get_symbol_price(symbol)
            if not current_price:
                self.logger.error("Failed to fetch current price")
                return None
            
            for i in range(num_grids):
                grid_price = lower_price + (price_step * i)
                
                if grid_price < current_price:
                    order = self.bot.client.futures_create_order(
                        symbol=symbol,
                        side='BUY',
                        type='LIMIT',
                        timeInForce='GTC',
                        quantity=quantity_per_grid,
                        price=str(grid_price)
                    )
                    buy_orders.append(self.bot.format_order_response(order))
                    self.logger.info(f"Buy order placed at {grid_price}: {order['orderId']}")
                
                elif grid_price > current_price:
                    order = self.bot.client.futures_create_order(
                        symbol=symbol,
                        side='SELL',
                        type='LIMIT',
                        timeInForce='GTC',
                        quantity=quantity_per_grid,
                        price=str(grid_price)
                    )
                    sell_orders.append(self.bot.format_order_response(order))
                    self.logger.info(f"Sell order placed at {grid_price}: {order['orderId']}")
            
            self.logger.info(f"Grid setup complete: {len(buy_orders)} buy orders, {len(sell_orders)} sell orders")
            
            return {
                'buy_orders': buy_orders,
                'sell_orders': sell_orders,
                'current_price': current_price
            }
            
        except BinanceAPIException as e:
            self.logger.error(f"Binance API error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error placing grid orders: {str(e)}")
            return None

def execute(bot, symbol, lower_price, upper_price, num_grids, quantity_per_grid):
    grid_order = GridOrder(bot)
    result = grid_order.place_order(symbol, lower_price, upper_price, num_grids, quantity_per_grid)
    
    if result:
        print(f"\nGrid Orders Placed Successfully:")
        print(f"Symbol: {symbol}")
        print(f"Current Price: {result['current_price']}")
        print(f"Price Range: {lower_price} - {upper_price}")
        print(f"\nBuy Orders: {len(result['buy_orders'])}")
        for order in result['buy_orders']:
            print(f"  Order ID: {order['orderId']}, Price: {order['price']}")
        print(f"\nSell Orders: {len(result['sell_orders'])}")
        for order in result['sell_orders']:
            print(f"  Order ID: {order['orderId']}, Price: {order['price']}")
    else:
        print("\nFailed to place grid orders. Check bot.log for details.")
    
    return result
