"""
Generate sample portfolio/trading data for testing the agent.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Generate 2 years of daily returns data
np.random.seed(42)
dates = pd.date_range(end=datetime.now(), periods=500, freq='D')

# Simulate portfolio returns (with some realistic characteristics)
daily_returns = np.random.normal(0.0005, 0.012, len(dates))  # ~12% annual return, ~19% volatility
daily_returns[100:110] = np.random.normal(-0.02, 0.01, 10)  # Simulate a drawdown period

# Calculate cumulative value starting from 10,000
portfolio_value = 10000 * (1 + pd.Series(daily_returns)).cumprod()

# Create DataFrame
data = pd.DataFrame({
    'date': dates,
    'daily_return': daily_returns,
    'portfolio_value': portfolio_value,
    'benchmark_value': 10000 * (1 + pd.Series(np.random.normal(0.0003, 0.01, len(dates)))).cumprod()
})

# Save to CSV
data.to_csv('data/portfolio.csv', index=False)
print("✅ Sample portfolio data created: data/portfolio.csv")
print(f"   Date range: {dates[0].date()} to {dates[-1].date()}")
print(f"   Starting value: $10,000")
print(f"   Final value: ${portfolio_value.iloc[-1]:,.2f}")
print(f"   Total return: {(portfolio_value.iloc[-1] / 10000 - 1) * 100:.2f}%")
