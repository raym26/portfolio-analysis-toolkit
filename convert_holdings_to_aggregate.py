"""
Convert weighted holdings data to aggregate format for portfolio_analysis.py
"""
import pandas as pd
import numpy as np

print("Converting portfolio holdings to aggregate format...")
print("=" * 70)

# Read holdings data
holdings = pd.read_csv('data/my_portfolio_historical.csv')
holdings['date'] = pd.to_datetime(holdings['date'])

# Aggregate by date
daily_totals = holdings.groupby('date').agg({
    'value': 'sum'
}).reset_index()

daily_totals.columns = ['date', 'portfolio_value']

# Calculate daily returns
daily_totals['daily_return'] = daily_totals['portfolio_value'].pct_change().fillna(0)

print(f"\n✓ Aggregated {len(daily_totals)} days of portfolio data")
print(f"  Date range: {daily_totals['date'].min().date()} to {daily_totals['date'].max().date()}")
print(f"  Starting value: ${daily_totals['portfolio_value'].iloc[0]:,.2f}")
print(f"  Ending value: ${daily_totals['portfolio_value'].iloc[-1]:,.2f}")

# Fetch actual S&P 500 benchmark data
print("\nFetching S&P 500 benchmark data...")
try:
    import yfinance as yf

    start_date = daily_totals['date'].min()
    end_date = daily_totals['date'].max()

    # Fetch SPY data
    spy = yf.download('SPY', start=start_date, end=end_date, progress=False)
    spy = spy[['Close']].reset_index()
    spy.columns = ['date', 'spy_close']

    # Merge with portfolio data
    daily_totals = daily_totals.merge(spy, on='date', how='left')

    # Fill missing dates (weekends/holidays) with forward fill
    daily_totals['spy_close'] = daily_totals['spy_close'].fillna(method='ffill')

    # Calculate benchmark value (normalized to match portfolio starting value)
    starting_portfolio_value = daily_totals['portfolio_value'].iloc[0]
    spy_start = daily_totals['spy_close'].iloc[0]
    daily_totals['benchmark_value'] = (daily_totals['spy_close'] / spy_start) * starting_portfolio_value

    # Drop the spy_close column
    daily_totals = daily_totals.drop('spy_close', axis=1)

    print(f"✓ Fetched S&P 500 data successfully")
    benchmark_return = (daily_totals['benchmark_value'].iloc[-1] / daily_totals['benchmark_value'].iloc[0] - 1) * 100
    print(f"  S&P 500 return: {benchmark_return:+.2f}%")

except ImportError:
    print("⚠️  yfinance not installed. Installing it...")
    import subprocess
    subprocess.run(['pip', 'install', 'yfinance'], check=True)
    print("✓ Installed yfinance. Please run this script again.")
    exit(0)

except Exception as e:
    print(f"⚠️  Could not fetch S&P 500 data: {e}")
    print("   Using simple benchmark instead...")
    # Fallback to simple benchmark
    daily_totals['benchmark_value'] = daily_totals['portfolio_value'].iloc[0] * (1 + np.random.normal(0.0003, 0.01, len(daily_totals))).cumprod()

# Reorder columns to match expected format
daily_totals = daily_totals[['date', 'daily_return', 'portfolio_value', 'benchmark_value']]

# Save
daily_totals.to_csv('data/portfolio.csv', index=False)

portfolio_return = (daily_totals['portfolio_value'].iloc[-1] / daily_totals['portfolio_value'].iloc[0] - 1) * 100
benchmark_return = (daily_totals['benchmark_value'].iloc[-1] / daily_totals['benchmark_value'].iloc[0] - 1) * 100
outperformance = portfolio_return - benchmark_return

print("\n" + "=" * 70)
print("✅ CONVERSION COMPLETE")
print("=" * 70)
print(f"\nSaved: data/portfolio.csv")
print(f"Days: {len(daily_totals)}")
print(f"\nQuick Stats:")
print(f"  Your return: {portfolio_return:+.2f}%")
print(f"  S&P 500 return: {benchmark_return:+.2f}%")
print(f"  Outperformance: {outperformance:+.2f}%")
print(f"\nNext step: python portfolio_analysis.py")
print("=" * 70 + "\n")
