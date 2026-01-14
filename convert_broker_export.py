"""
Convert a simple broker export into full historical portfolio data.
You only need to export ONCE - the script fetches historical prices automatically.
"""

from dotenv import load_dotenv
load_dotenv()
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def convert_simple_holdings_to_historical():
    """
    This example shows how to convert a SIMPLE broker export
    into a full historical analysis.

    You only need to provide:
    - Ticker symbols
    - Number of shares

    The agent will fetch historical prices and create the full dataset.
    """

    prompt = """
    I have my current portfolio holdings in a simple format.
    Please help me create a full historical analysis.

    Here are my current holdings (as of today):

    Ticker: VTI (Vanguard Total Stock Market ETF)
    Shares: 500

    Ticker: BND (Vanguard Total Bond Market ETF)
    Shares: 1200

    Ticker: AAPL (Apple Inc)
    Shares: 150

    Ticker: MSFT (Microsoft Corp)
    Shares: 100

    Ticker: JNJ (Johnson & Johnson)
    Shares: 200

    Please:
    1. Use yfinance (or similar) to fetch historical daily prices for the last 1 year
    2. Calculate the historical value of each position (shares × price on each day)
    3. Create a CSV with columns: date, ticker, shares, price, value, asset_type
    4. Classify each ticker by asset_type (stock, stock_etf, bond_etf)
    5. Save as 'data/my_portfolio_historical.csv'
    6. Also create a summary showing:
       - Starting portfolio value
       - Ending portfolio value
       - Return %
       - Current allocation by position

    Install yfinance if needed: pip install yfinance
    """

    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash"],
        permission_mode="acceptEdits",
        cwd=".",
    )

    print("\n" + "="*70)
    print("   CONVERTING SIMPLE HOLDINGS TO HISTORICAL DATA")
    print("="*70 + "\n")
    print("The agent will:")
    print("  1. Fetch historical prices from Yahoo Finance")
    print("  2. Calculate daily portfolio values")
    print("  3. Create a complete dataset for analysis")
    print("\n" + "="*70 + "\n")

    async for message in query(prompt=prompt, options=options):
        print(message)

    print("\n" + "="*70)
    print("Done! Now you can run the full weighted portfolio analysis.")
    print("="*70 + "\n")


async def convert_actual_broker_csv():
    """
    If you already have a CSV export from your broker, use this.
    Most broker exports have: Symbol, Quantity, Price, Value
    """

    prompt = """
    I have a CSV export from my broker at 'data/my_broker_export.csv'.

    Please:
    1. Read the file and show me what columns it has
    2. Identify which columns contain: ticker symbol, shares, current price, current value
    3. Use yfinance to fetch 1 year of historical prices for each ticker
    4. Create the full historical dataset with columns: date, ticker, shares, price, value
    5. Add an 'asset_type' column (classify as stock, bond_etf, stock_etf, cash based on ticker)
    6. Save as 'data/my_portfolio_historical.csv'
    7. Create a summary report showing current allocation

    If yfinance isn't installed, install it first: pip install yfinance
    """

    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash"],
        permission_mode="acceptEdits",
        cwd=".",
    )

    async for message in query(prompt=prompt, options=options):
        print(message)


async def just_analyze_current_snapshot():
    """
    If you only care about TODAY's allocation (no historical analysis),
    this is the simplest option.
    """

    prompt = """
    I have my current portfolio holdings:

    AAPL: $45,000 (25% of portfolio)
    MSFT: $38,000 (21%)
    VTI: $60,000 (33%)
    BND: $30,000 (17%)
    Cash: $7,000 (4%)

    Total: $180,000

    I'm 58 years old and planning to retire at 65.

    Please analyze:
    1. Is my concentration risk too high? (any single stock >10% is risky)
    2. Is my stock/bond allocation appropriate for my age?
       (Rule of thumb: age in bonds, so I should be ~60/40 stocks/bonds)
    3. What specific rebalancing moves should I consider?
    4. Create a pie chart showing my current allocation
    5. What are the risks I should be aware of?

    Save the chart as 'current_allocation.png'
    """

    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash"],
        permission_mode="acceptEdits",
        cwd=".",
    )

    async for message in query(prompt=prompt, options=options):
        print(message)


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════════════╗
    ║   THREE WAYS TO ANALYZE YOUR BROKER DATA                           ║
    ╚════════════════════════════════════════════════════════════════════╝

    Choose the approach that matches your data:

    Option 1: I have a CSV export from my broker
    -----------------------------------------------
    Run: convert_actual_broker_csv()
    - Reads your broker CSV
    - Fetches historical prices automatically
    - Creates full historical analysis

    Option 2: I'll just type my holdings manually
    -----------------------------------------------
    Run: convert_simple_holdings_to_historical()
    - Edit the code above with your tickers and shares
    - Fetches historical prices automatically
    - Creates full historical analysis

    Option 3: I only want to analyze TODAY (no history)
    ----------------------------------------------------
    Run: just_analyze_current_snapshot()
    - Just need current values
    - No historical data needed
    - Quick concentration/allocation check

    """)

    # Uncomment the one you want to run:

    # asyncio.run(convert_simple_holdings_to_historical())
    # asyncio.run(convert_actual_broker_csv())
    # asyncio.run(just_analyze_current_snapshot())

    print("\nUncomment one of the options above and run the script!")
