import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot import BasicBot
import market_orders
import limit_orders
from advanced import stop_limit, oco, twap, grid

def print_banner():
    banner = """
    ╔═══════════════════════════════════════════════════════╗
    ║       Binance Futures Trading Bot - Testnet          ║
    ║                                                       ║
    ║  Professional Order Execution System                  ║
    ╚═══════════════════════════════════════════════════════╝
    """
    print(banner)

def print_menu():
    menu = """
    Available Order Types:
    
    Basic Orders:
      1. Market Order      - Execute immediately at current price
      2. Limit Order       - Execute at specified price or better
    
    Advanced Orders:
      3. Stop-Limit Order  - Trigger limit order when stop price hit
      4. OCO Order         - One-Cancels-Other (Take-Profit + Stop-Loss)
      5. TWAP Order        - Time-Weighted Average Price execution
      6. Grid Order        - Automated buy-low/sell-high strategy
    
    Other Options:
      7. Help              - Show detailed usage examples
      8. Exit              - Close the application
    
    """
    print(menu)

def print_help():
    help_text = """
    ═══════════════════════════════════════════════════════════
                        USAGE EXAMPLES
    ═══════════════════════════════════════════════════════════
    
    1. MARKET ORDER
       - Executes immediately at best available price
       - Required: symbol, side (BUY/SELL), quantity
       - Example: BTCUSDT BUY 0.01
    
    2. LIMIT ORDER
       - Executes only at specified price or better
       - Required: symbol, side, quantity, price
       - Example: BTCUSDT SELL 0.01 45000
    
    3. STOP-LIMIT ORDER
       - Triggers when stop price is reached, then places limit order
       - Required: symbol, side, quantity, stop_price, limit_price
       - Example: BTCUSDT SELL 0.01 44000 43900
       - Use Case: Automate stop-loss with price control
    
    4. OCO ORDER (One-Cancels-Other)
       - Places take-profit and stop-loss simultaneously
       - When one executes, the other is cancelled
       - Required: symbol, side, quantity, take_profit, stop_loss
       - Example: BTCUSDT BUY 0.01 46000 43000
       - Use Case: Risk management for open positions
    
    5. TWAP ORDER (Time-Weighted Average Price)
       - Splits large order into smaller chunks over time
       - Reduces market impact and gets better average price
       - Required: symbol, side, total_quantity, num_orders, interval
       - Example: BTCUSDT BUY 0.1 10 30
       - Use Case: Large orders without moving the market
    
    6. GRID ORDER
       - Places multiple buy and sell orders at different price levels
       - Automated range trading strategy
       - Required: symbol, lower_price, upper_price, num_grids, quantity
       - Example: BTCUSDT 43000 47000 10 0.01
       - Use Case: Profit from price oscillations in range
    
    ═══════════════════════════════════════════════════════════
    
    TIPS:
    - All prices in USDT for USDT-M futures
    - Minimum order sizes vary by symbol
    - Check bot.log for detailed execution logs
    - Use testnet funds only - no real money at risk
    
    """
    print(help_text)

def get_input(prompt, input_type=str):
    while True:
        try:
            value = input(prompt).strip()
            if not value:
                print("Input cannot be empty. Please try again.")
                continue
            return input_type(value)
        except ValueError:
            print(f"Invalid input. Expected {input_type.__name__}. Please try again.")

def handle_market_order(bot):
    print("\n--- Market Order ---")
    symbol = get_input("Enter symbol (e.g., BTCUSDT): ")
    side = get_input("Enter side (BUY/SELL): ")
    quantity = get_input("Enter quantity: ", float)
    
    market_orders.execute(bot, symbol, side, quantity)

def handle_limit_order(bot):
    print("\n--- Limit Order ---")
    symbol = get_input("Enter symbol (e.g., BTCUSDT): ")
    side = get_input("Enter side (BUY/SELL): ")
    quantity = get_input("Enter quantity: ", float)
    price = get_input("Enter limit price: ", float)
    
    limit_orders.execute(bot, symbol, side, quantity, price)

def handle_stop_limit_order(bot):
    print("\n--- Stop-Limit Order ---")
    symbol = get_input("Enter symbol (e.g., BTCUSDT): ")
    side = get_input("Enter side (BUY/SELL): ")
    quantity = get_input("Enter quantity: ", float)
    stop_price = get_input("Enter stop price: ", float)
    limit_price = get_input("Enter limit price: ", float)
    
    stop_limit.execute(bot, symbol, side, quantity, stop_price, limit_price)

def handle_oco_order(bot):
    print("\n--- OCO Order (One-Cancels-Other) ---")
    symbol = get_input("Enter symbol (e.g., BTCUSDT): ")
    side = get_input("Enter position side (BUY/SELL - your current position): ")
    quantity = get_input("Enter quantity: ", float)
    take_profit = get_input("Enter take-profit price: ", float)
    stop_loss = get_input("Enter stop-loss price: ", float)
    
    oco.execute(bot, symbol, side, quantity, take_profit, stop_loss)

def handle_twap_order(bot):
    print("\n--- TWAP Order (Time-Weighted Average Price) ---")
    symbol = get_input("Enter symbol (e.g., BTCUSDT): ")
    side = get_input("Enter side (BUY/SELL): ")
    total_quantity = get_input("Enter total quantity: ", float)
    num_orders = get_input("Enter number of orders to split into: ", int)
    interval = get_input("Enter interval between orders (seconds): ", int)
    
    print(f"\nThis will place {num_orders} orders of {total_quantity/num_orders} each, {interval}s apart.")
    confirm = input("Continue? (yes/no): ").lower()
    
    if confirm == 'yes':
        twap.execute(bot, symbol, side, total_quantity, num_orders, interval)
    else:
        print("TWAP order cancelled.")

def handle_grid_order(bot):
    print("\n--- Grid Order ---")
    symbol = get_input("Enter symbol (e.g., BTCUSDT): ")
    lower_price = get_input("Enter lower price boundary: ", float)
    upper_price = get_input("Enter upper price boundary: ", float)
    num_grids = get_input("Enter number of grid levels: ", int)
    quantity = get_input("Enter quantity per grid: ", float)
    
    print(f"\nThis will place {num_grids} orders between {lower_price} and {upper_price}")
    confirm = input("Continue? (yes/no): ").lower()
    
    if confirm == 'yes':
        grid.execute(bot, symbol, lower_price, upper_price, num_grids, quantity)
    else:
        print("Grid order cancelled.")

def main():
    print_banner()
    
    try:
        bot = BasicBot()
        print("\n✓ Bot initialized successfully")
        print("✓ Connected to Binance Futures Testnet")
        print("✓ Logging enabled (bot.log)")
    except Exception as e:
        print(f"\n✗ Error initializing bot: {str(e)}")
        print("\nPlease ensure:")
        print("1. You have created a .env file with your API credentials")
        print("2. Your API key and secret are correct")
        print("3. You have installed all dependencies (pip install -r requirements.txt)")
        return
    
    while True:
        print_menu()
        choice = input("Select an option (1-8): ").strip()
        
        if choice == '1':
            handle_market_order(bot)
        elif choice == '2':
            handle_limit_order(bot)
        elif choice == '3':
            handle_stop_limit_order(bot)
        elif choice == '4':
            handle_oco_order(bot)
        elif choice == '5':
            handle_twap_order(bot)
        elif choice == '6':
            handle_grid_order(bot)
        elif choice == '7':
            print_help()
        elif choice == '8':
            print("\n✓ Thank you for using Binance Futures Trading Bot")
            print("✓ All operations logged to bot.log")
            break
        else:
            print("\n✗ Invalid option. Please select 1-8.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
