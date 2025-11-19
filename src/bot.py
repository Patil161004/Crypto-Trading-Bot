import logging
import os
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

load_dotenv()

class BasicBot:
    def __init__(self, api_key=None, api_secret=None, testnet=True):
        self.api_key = api_key or os.getenv('BINANCE_API_KEY')
        self.api_secret = api_secret or os.getenv('BINANCE_API_SECRET')
        
        if not self.api_key or not self.api_secret:
            raise ValueError("API credentials not found")
        
        self.testnet = testnet
        self.client = Client(self.api_key, self.api_secret, testnet=self.testnet)
        
        if testnet:
            self.client.API_URL = 'https://testnet.binancefuture.com'
        
        self.logger = self._setup_logger()
        self.logger.info("Bot initialized successfully")
    
    def _setup_logger(self):
        logger = logging.getLogger('BinanceBot')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler('bot.log')
            handler.setLevel(logging.INFO)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def validate_symbol(self, symbol):
        try:
            exchange_info = self.client.futures_exchange_info()
            valid_symbols = [s['symbol'] for s in exchange_info['symbols']]
            
            if symbol.upper() not in valid_symbols:
                self.logger.error(f"Invalid symbol: {symbol}")
                return False
            
            return True
        except Exception as e:
            self.logger.error(f"Error validating symbol: {str(e)}")
            return False
    
    def validate_quantity(self, symbol, quantity):
        try:
            quantity = float(quantity)
            if quantity <= 0:
                self.logger.error(f"Quantity must be positive: {quantity}")
                return False
            
            exchange_info = self.client.futures_exchange_info()
            for s in exchange_info['symbols']:
                if s['symbol'] == symbol.upper():
                    for filter_item in s['filters']:
                        if filter_item['filterType'] == 'LOT_SIZE':
                            min_qty = float(filter_item['minQty'])
                            max_qty = float(filter_item['maxQty'])
                            step_size = float(filter_item['stepSize'])
                            
                            if quantity < min_qty or quantity > max_qty:
                                self.logger.error(f"Quantity {quantity} outside range [{min_qty}, {max_qty}]")
                                return False
            
            return True
        except ValueError:
            self.logger.error(f"Invalid quantity format: {quantity}")
            return False
        except Exception as e:
            self.logger.error(f"Error validating quantity: {str(e)}")
            return False
    
    def validate_price(self, symbol, price):
        try:
            price = float(price)
            if price <= 0:
                self.logger.error(f"Price must be positive: {price}")
                return False
            
            return True
        except ValueError:
            self.logger.error(f"Invalid price format: {price}")
            return False
        except Exception as e:
            self.logger.error(f"Error validating price: {str(e)}")
            return False
    
    def get_symbol_price(self, symbol):
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol.upper())
            return float(ticker['price'])
        except Exception as e:
            self.logger.error(f"Error fetching price for {symbol}: {str(e)}")
            return None
    
    def format_order_response(self, order):
        return {
            'orderId': order.get('orderId'),
            'symbol': order.get('symbol'),
            'status': order.get('status'),
            'type': order.get('type'),
            'side': order.get('side'),
            'price': order.get('price'),
            'quantity': order.get('origQty'),
            'executed_qty': order.get('executedQty'),
            'timestamp': order.get('updateTime')
        }
