"""
Generate realistic portfolio data WITH individual holdings for weighted analysis.
This is what you actually need for proper retirement portfolio analysis.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)

# Define a realistic retirement-appropriate portfolio
# Mix of stocks, bonds, and some individual positions
holdings = {
    'VTI': {'name': 'Vanguard Total Stock Market', 'type': 'stock_etf', 'initial_shares': 500, 'initial_price': 220.0, 'volatility': 0.015},
    'VXUS': {'name': 'Vanguard Total International', 'type': 'stock_etf', 'initial_shares': 300, 'initial_price': 60.0, 'volatility': 0.018},
    'BND': {'name': 'Vanguard Total Bond Market', 'type': 'bond_etf', 'initial_shares': 1000, 'initial_price': 75.0, 'volatility': 0.005},
    'AAPL': {'name': 'Apple Inc', 'type': 'stock', 'initial_shares': 200, 'initial_price': 180.0, 'volatility': 0.020},
    'MSFT': {'name': 'Microsoft Corp', 'type': 'stock', 'initial_shares': 150, 'initial_price': 380.0, 'volatility': 0.018},
    'JNJ': {'name': 'Johnson & Johnson', 'type': 'stock', 'initial_shares': 300, 'initial_price': 160.0, 'volatility': 0.012},
}

# Generate 1 year of daily data (252 trading days)
num_days = 252
dates = pd.date_range(end=datetime.now(), periods=num_days, freq='B')  # Business days only

# Generate price movements for each holding
portfolio_data = []

for date in dates:
    day_num = len([d for d in dates if d <= date]) - 1

    for ticker, info in holdings.items():
        # Generate realistic price movement
        # Bonds are less volatile, stocks more volatile
        daily_return = np.random.normal(0.0004, info['volatility'])  # ~10% annual with varying volatility

        # Add some correlation between assets (market moves together)
        market_shock = np.random.normal(0, 0.01) if np.random.random() < 0.1 else 0
        daily_return += market_shock * 0.5

        # Calculate current price
        price = info['initial_price'] * (1 + daily_return) ** day_num

        # Calculate position value
        shares = info['initial_shares']
        value = shares * price

        portfolio_data.append({
            'date': date,
            'ticker': ticker,
            'asset_name': info['name'],
            'asset_type': info['type'],
            'shares': shares,
            'price': price,
            'value': value
        })

# Create DataFrame
df = pd.DataFrame(portfolio_data)

# Calculate portfolio-level metrics for each date
portfolio_summary = []
for date in dates:
    day_data = df[df['date'] == date]
    total_value = day_data['value'].sum()

    summary_row = {
        'date': date,
        'total_portfolio_value': total_value,
        'stock_value': day_data[day_data['asset_type'].str.contains('stock')]['value'].sum(),
        'bond_value': day_data[day_data['asset_type'] == 'bond_etf']['value'].sum(),
        'num_positions': len(day_data),
    }

    # Add individual position values
    for ticker in holdings.keys():
        ticker_value = day_data[day_data['ticker'] == ticker]['value'].values[0]
        summary_row[f'{ticker}_value'] = ticker_value
        summary_row[f'{ticker}_weight'] = ticker_value / total_value

    portfolio_summary.append(summary_row)

# Save the detailed holdings data
df.to_csv('data/portfolio_holdings.csv', index=False)

# Save the portfolio summary
summary_df = pd.DataFrame(portfolio_summary)
summary_df.to_csv('data/portfolio_summary.csv', index=False)

# Print summary
initial_value = summary_df['total_portfolio_value'].iloc[0]
final_value = summary_df['total_portfolio_value'].iloc[-1]
total_return = (final_value / initial_value - 1) * 100

print("✅ Weighted portfolio data created!")
print("\nFiles created:")
print("  📊 data/portfolio_holdings.csv - Detailed holdings with shares, prices, values")
print("  📈 data/portfolio_summary.csv - Daily portfolio totals and position weights")
print(f"\nPortfolio Summary:")
print(f"  Date range: {dates[0].date()} to {dates[-1].date()}")
print(f"  Starting value: ${initial_value:,.2f}")
print(f"  Final value: ${final_value:,.2f}")
print(f"  Total return: {total_return:.2f}%")
print(f"\nInitial Allocation:")
for ticker, info in holdings.items():
    initial_val = info['initial_shares'] * info['initial_price']
    weight = initial_val / initial_value * 100
    print(f"  {ticker:6s} ({info['type']:12s}): ${initial_val:>10,.0f} ({weight:>5.1f}%)")

print(f"\nFinal Allocation:")
final_summary = summary_df.iloc[-1]
for ticker in holdings.keys():
    final_val = final_summary[f'{ticker}_value']
    weight = final_summary[f'{ticker}_weight'] * 100
    print(f"  {ticker:6s}: ${final_val:>10,.0f} ({weight:>5.1f}%)")

print("\n💡 Now you can analyze:")
print("  - Position-level performance")
print("  - Asset allocation drift (stocks vs bonds)")
print("  - Concentration risk (is any single stock too large?)")
print("  - Contribution to returns by position")
print("  - Rebalancing opportunities")
