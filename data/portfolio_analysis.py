#!/usr/bin/env python3
"""
Comprehensive Retirement Portfolio Analysis Script
"""

import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking charts
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def classify_asset_type(ticker):
    """Classify asset by ticker symbol"""
    ticker_upper = ticker.upper()

    # Bond ETFs
    bond_indicators = ['B', 'BND', 'AGG', 'TLT', 'TIP', 'LQD', 'HYG', 'VCIT', 'VCSH']
    if ticker_upper.endswith('B') and len(ticker_upper) <= 4:
        return 'bond_etf'
    for indicator in bond_indicators:
        if indicator in ticker_upper:
            return 'bond_etf'

    # Stock ETFs
    stock_etfs = ['VTI', 'VOO', 'SPY', 'VT', 'VXUS', 'QQQ', 'IWM', 'IVV', 'VEA',
                  'VWO', 'IUSG', 'BLOK', 'VNQ', 'IUSG']
    if ticker_upper in stock_etfs:
        return 'stock_etf'

    # Everything else is a stock
    return 'stock'

def fetch_historical_data(portfolio_df, days=365):
    """Fetch historical price data for all tickers"""
    print("Fetching historical data for all tickers...")

    tickers = portfolio_df['Symbol'].tolist()
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    historical_data = []

    for idx, ticker in enumerate(tickers):
        try:
            print(f"Fetching {ticker} ({idx+1}/{len(tickers)})...")
            stock = yf.Ticker(ticker)
            hist = stock.history(start=start_date, end=end_date)

            if hist.empty:
                print(f"  Warning: No data for {ticker}")
                continue

            # Get shares from portfolio
            shares = portfolio_df[portfolio_df['Symbol'] == ticker]['Quantity'].values[0]
            name = portfolio_df[portfolio_df['Symbol'] == ticker]['Name'].values[0]
            asset_type = classify_asset_type(ticker)

            # Calculate position value for each day
            for date, row in hist.iterrows():
                historical_data.append({
                    'date': date.date(),
                    'ticker': ticker,
                    'asset_name': name,
                    'asset_type': asset_type,
                    'shares': shares,
                    'price': row['Close'],
                    'value': shares * row['Close']
                })
        except Exception as e:
            print(f"  Error fetching {ticker}: {str(e)}")

    return pd.DataFrame(historical_data)

def calculate_concentration_risk(portfolio_df):
    """Analyze concentration risk"""
    total_value = portfolio_df['Value'].sum()
    portfolio_df['allocation_pct'] = (portfolio_df['Value'] / total_value) * 100
    portfolio_df = portfolio_df.sort_values('allocation_pct', ascending=False)

    # Flag positions over 10%
    risky_positions = portfolio_df[portfolio_df['allocation_pct'] > 10]

    return portfolio_df, risky_positions

def analyze_asset_allocation(historical_df):
    """Calculate asset allocation over time"""
    allocation_over_time = historical_df.groupby(['date', 'asset_type'])['value'].sum().reset_index()

    # Pivot to get asset types as columns
    allocation_pivot = allocation_over_time.pivot(index='date', columns='asset_type', values='value').fillna(0)

    # Calculate percentages
    allocation_pivot['total'] = allocation_pivot.sum(axis=1)
    for col in allocation_pivot.columns:
        if col != 'total':
            allocation_pivot[f'{col}_pct'] = (allocation_pivot[col] / allocation_pivot['total']) * 100

    return allocation_pivot

def calculate_volatility(historical_df):
    """Calculate annualized volatility for portfolio and individual positions"""
    # Portfolio total value by date
    portfolio_value = historical_df.groupby('date')['value'].sum().reset_index()
    portfolio_value = portfolio_value.sort_values('date')

    # Calculate daily returns
    portfolio_value['returns'] = portfolio_value['value'].pct_change()

    # Annualized volatility (252 trading days)
    portfolio_volatility = portfolio_value['returns'].std() * np.sqrt(252)

    # Individual position volatilities
    position_volatilities = []
    for ticker in historical_df['ticker'].unique():
        ticker_data = historical_df[historical_df['ticker'] == ticker].sort_values('date')
        ticker_data['returns'] = ticker_data['value'].pct_change()
        vol = ticker_data['returns'].std() * np.sqrt(252)
        position_volatilities.append({
            'ticker': ticker,
            'annualized_volatility': vol
        })

    vol_df = pd.DataFrame(position_volatilities).sort_values('annualized_volatility', ascending=False)

    return portfolio_volatility, vol_df, portfolio_value

def calculate_drawdown(portfolio_value_df):
    """Calculate maximum drawdown and recovery time"""
    portfolio_value_df = portfolio_value_df.sort_values('date')
    portfolio_value_df['cummax'] = portfolio_value_df['value'].cummax()
    portfolio_value_df['drawdown'] = (portfolio_value_df['value'] - portfolio_value_df['cummax']) / portfolio_value_df['cummax'] * 100

    max_drawdown = portfolio_value_df['drawdown'].min()
    max_dd_date = portfolio_value_df[portfolio_value_df['drawdown'] == max_drawdown]['date'].values[0]

    # Find recovery time
    max_dd_idx = portfolio_value_df[portfolio_value_df['drawdown'] == max_drawdown].index[0]
    recovery_df = portfolio_value_df[portfolio_value_df.index > max_dd_idx]
    recovery_dates = recovery_df[recovery_df['drawdown'] >= -0.1]['date']

    if len(recovery_dates) > 0:
        recovery_date = recovery_dates.values[0]
        recovery_days = (pd.to_datetime(recovery_date) - pd.to_datetime(max_dd_date)).days
    else:
        recovery_date = None
        recovery_days = None

    return portfolio_value_df, max_drawdown, max_dd_date, recovery_date, recovery_days

def create_allocation_chart(allocation_pivot):
    """Create asset allocation over time chart"""
    fig, ax = plt.subplots(figsize=(12, 6))

    pct_cols = [col for col in allocation_pivot.columns if col.endswith('_pct')]
    asset_types = [col.replace('_pct', '') for col in pct_cols]

    for col, asset_type in zip(pct_cols, asset_types):
        ax.plot(allocation_pivot.index, allocation_pivot[col], label=asset_type.replace('_', ' ').title(), linewidth=2)

    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Allocation (%)', fontsize=12)
    ax.set_title('Asset Allocation Over Time', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('asset_allocation_over_time.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Created: asset_allocation_over_time.png")

def create_volatility_chart(vol_df, portfolio_df):
    """Create volatility by position chart"""
    # Merge with portfolio to get values
    vol_with_value = vol_df.merge(
        portfolio_df[['Symbol', 'Value', 'allocation_pct']],
        left_on='ticker',
        right_on='Symbol'
    )

    # Take top 15 positions by value
    top_positions = vol_with_value.nlargest(15, 'Value')

    fig, ax = plt.subplots(figsize=(12, 8))

    colors = plt.cm.RdYlGn_r(top_positions['annualized_volatility'] / top_positions['annualized_volatility'].max())
    bars = ax.barh(range(len(top_positions)), top_positions['annualized_volatility'] * 100, color=colors)

    ax.set_yticks(range(len(top_positions)))
    ax.set_yticklabels(top_positions['ticker'])
    ax.set_xlabel('Annualized Volatility (%)', fontsize=12)
    ax.set_title('Volatility by Position (Top 15 Holdings)', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='x')

    # Add allocation percentage labels
    for i, (vol, alloc) in enumerate(zip(top_positions['annualized_volatility'] * 100, top_positions['allocation_pct'])):
        ax.text(vol + 1, i, f'{alloc:.1f}%', va='center', fontsize=9)

    plt.tight_layout()
    plt.savefig('volatility_by_position.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Created: volatility_by_position.png")

def create_drawdown_chart(portfolio_value_df):
    """Create portfolio drawdown chart"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Portfolio value
    ax1.plot(portfolio_value_df['date'], portfolio_value_df['value'], linewidth=2, color='blue')
    ax1.plot(portfolio_value_df['date'], portfolio_value_df['cummax'], linewidth=1,
             linestyle='--', color='green', alpha=0.7, label='All-time high')
    ax1.set_ylabel('Portfolio Value ($)', fontsize=12)
    ax1.set_title('Portfolio Value and Drawdown', fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

    # Drawdown
    ax2.fill_between(portfolio_value_df['date'], portfolio_value_df['drawdown'], 0,
                     color='red', alpha=0.3)
    ax2.plot(portfolio_value_df['date'], portfolio_value_df['drawdown'], linewidth=2, color='darkred')
    ax2.set_xlabel('Date', fontsize=12)
    ax2.set_ylabel('Drawdown (%)', fontsize=12)
    ax2.grid(True, alpha=0.3)

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('portfolio_drawdown.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Created: portfolio_drawdown.png")

def create_summary_chart(portfolio_df, allocation_pivot):
    """Create comprehensive portfolio summary with multiple subplots"""
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)

    # 1. Current allocation pie chart
    ax1 = fig.add_subplot(gs[0, 0])
    current_allocation = portfolio_df.groupby('asset_type')['Value'].sum()
    colors_pie = ['#ff9999', '#66b3ff', '#99ff99']
    ax1.pie(current_allocation.values, labels=[x.replace('_', ' ').title() for x in current_allocation.index],
            autopct='%1.1f%%', startangle=90, colors=colors_pie[:len(current_allocation)])
    ax1.set_title('Current Asset Allocation', fontsize=12, fontweight='bold')

    # 2. Stock/Bond split over time
    ax2 = fig.add_subplot(gs[0, 1])
    pct_cols = [col for col in allocation_pivot.columns if col.endswith('_pct')]
    asset_types = [col.replace('_pct', '') for col in pct_cols]

    for col, asset_type in zip(pct_cols, asset_types):
        ax2.plot(allocation_pivot.index, allocation_pivot[col],
                label=asset_type.replace('_', ' ').title(), linewidth=2)

    ax2.set_xlabel('Date', fontsize=10)
    ax2.set_ylabel('Allocation (%)', fontsize=10)
    ax2.set_title('Asset Allocation Over Time', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.3)
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)

    # 3. Top 5 positions by weight
    ax3 = fig.add_subplot(gs[1, :])
    top5 = portfolio_df.nlargest(5, 'allocation_pct')
    colors_bar = plt.cm.viridis(np.linspace(0.3, 0.9, len(top5)))
    bars = ax3.barh(range(len(top5)), top5['allocation_pct'], color=colors_bar)
    ax3.set_yticks(range(len(top5)))
    ax3.set_yticklabels([f"{row['Symbol']} - {row['Name'][:30]}" for _, row in top5.iterrows()])
    ax3.set_xlabel('Allocation (%)', fontsize=10)
    ax3.set_title('Top 5 Positions by Weight', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3, axis='x')

    # Add value labels
    for i, (pct, val) in enumerate(zip(top5['allocation_pct'], top5['Value'])):
        ax3.text(pct + 0.5, i, f'{pct:.1f}% (${val:,.0f})', va='center', fontsize=9)

    plt.savefig('my_portfolio_summary.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Created: my_portfolio_summary.png")

def generate_rebalancing_recommendations(portfolio_df, allocation_pivot):
    """Generate specific rebalancing recommendations for retirement"""
    # Current allocation
    current_allocation = portfolio_df.groupby('asset_type')['Value'].sum()
    total_value = portfolio_df['Value'].sum()

    current_pct = {}
    for asset_type in ['stock', 'stock_etf', 'bond_etf']:
        if asset_type in current_allocation.index:
            current_pct[asset_type] = (current_allocation[asset_type] / total_value) * 100
        else:
            current_pct[asset_type] = 0

    # Combine stocks
    current_stock_pct = current_pct.get('stock', 0) + current_pct.get('stock_etf', 0)
    current_bond_pct = current_pct.get('bond_etf', 0)

    # Target allocation for retirement (60/40 or 50/50)
    recommendations = []

    for target_name, target_stock, target_bond in [
        ("Conservative (50/50)", 50, 50),
        ("Moderate (60/40)", 60, 40),
    ]:
        stock_diff = target_stock - current_stock_pct
        bond_diff = target_bond - current_bond_pct

        stock_dollars = (stock_diff / 100) * total_value
        bond_dollars = (bond_diff / 100) * total_value

        recommendations.append({
            'target': target_name,
            'current_stock_pct': current_stock_pct,
            'current_bond_pct': current_bond_pct,
            'target_stock_pct': target_stock,
            'target_bond_pct': target_bond,
            'stock_change_dollars': stock_dollars,
            'bond_change_dollars': bond_dollars
        })

    return pd.DataFrame(recommendations)

def main():
    """Main analysis function"""
    print("="*60)
    print("RETIREMENT PORTFOLIO ANALYSIS")
    print("="*60)

    # Load portfolio
    portfolio = pd.read_csv('my_broker_export.csv')

    # Clean the Value column (remove commas)
    portfolio['Value'] = portfolio['Value'].replace(',', '', regex=True).astype(float)
    portfolio['Quantity'] = portfolio['Quantity'].astype(float)

    # Add asset type classification
    portfolio['asset_type'] = portfolio['Symbol'].apply(classify_asset_type)

    print(f"\nTotal portfolio value: ${portfolio['Value'].sum():,.2f}")
    print(f"Number of positions: {len(portfolio)}")

    # STEP 2: Fetch historical data
    historical_df = fetch_historical_data(portfolio, days=365)
    historical_df.to_csv('my_portfolio_historical.csv', index=False)
    print(f"\nSaved historical data to: my_portfolio_historical.csv")
    print(f"Historical records: {len(historical_df)}")

    # STEP 3A: Concentration Risk
    print("\n" + "="*60)
    print("CONCENTRATION RISK ANALYSIS")
    print("="*60)
    portfolio, risky_positions = calculate_concentration_risk(portfolio)

    print(f"\nPositions over 10% allocation (HIGH RISK for retirement):")
    if len(risky_positions) > 0:
        for _, row in risky_positions.iterrows():
            print(f"  ⚠️  {row['Symbol']:6s} - {row['allocation_pct']:5.2f}% (${row['Value']:,.2f})")
    else:
        print("  ✓ None - good diversification!")

    print(f"\nTop 5 largest positions:")
    for _, row in portfolio.head(5).iterrows():
        print(f"  {row['Symbol']:6s} - {row['allocation_pct']:5.2f}% (${row['Value']:,.2f})")

    # STEP 3B: Asset Allocation
    print("\n" + "="*60)
    print("ASSET ALLOCATION")
    print("="*60)

    allocation_pivot = analyze_asset_allocation(historical_df)

    # Current allocation
    current_allocation = portfolio.groupby('asset_type')['Value'].sum()
    total_value = portfolio['Value'].sum()

    print("\nCurrent allocation:")
    for asset_type, value in current_allocation.items():
        pct = (value / total_value) * 100
        print(f"  {asset_type.replace('_', ' ').title():15s}: {pct:5.2f}% (${value:,.2f})")

    # Check retirement appropriateness
    stock_pct = 0
    bond_pct = 0
    if 'stock' in current_allocation.index:
        stock_pct += (current_allocation['stock'] / total_value) * 100
    if 'stock_etf' in current_allocation.index:
        stock_pct += (current_allocation['stock_etf'] / total_value) * 100
    if 'bond_etf' in current_allocation.index:
        bond_pct = (current_allocation['bond_etf'] / total_value) * 100

    print(f"\n📊 Stock/Bond Split: {stock_pct:.1f}% stocks / {bond_pct:.1f}% bonds")

    if bond_pct < 30:
        print("  ⚠️  WARNING: Very low bond allocation for retirement!")
        print("     Typical retirement portfolios: 40-50% bonds")

    create_allocation_chart(allocation_pivot)

    # STEP 3C: Volatility Analysis
    print("\n" + "="*60)
    print("VOLATILITY ANALYSIS")
    print("="*60)

    portfolio_vol, vol_df, portfolio_value = calculate_volatility(historical_df)
    print(f"\nPortfolio annualized volatility: {portfolio_vol*100:.2f}%")

    if portfolio_vol > 0.20:
        print("  ⚠️  HIGH volatility for retirement portfolio!")
        print("     Target for retirement: <15%")

    print(f"\nTop 5 most volatile positions:")
    vol_with_ticker = vol_df.merge(portfolio[['Symbol', 'allocation_pct']],
                                    left_on='ticker', right_on='Symbol')
    for _, row in vol_with_ticker.head(5).iterrows():
        print(f"  {row['ticker']:6s} - {row['annualized_volatility']*100:5.2f}% volatility ({row['allocation_pct']:.2f}% of portfolio)")

    create_volatility_chart(vol_df, portfolio)

    # STEP 3D: Drawdown Analysis
    print("\n" + "="*60)
    print("DRAWDOWN ANALYSIS")
    print("="*60)

    portfolio_value_dd, max_dd, max_dd_date, recovery_date, recovery_days = calculate_drawdown(portfolio_value)

    print(f"\nMaximum drawdown: {max_dd:.2f}%")
    print(f"Occurred on: {max_dd_date}")

    if recovery_date:
        print(f"Recovered on: {recovery_date}")
        print(f"Recovery time: {recovery_days} days")
    else:
        print("Status: Not yet recovered to previous high")

    if abs(max_dd) > 15:
        print("  ⚠️  Significant drawdown for retirement portfolio!")

    create_drawdown_chart(portfolio_value_dd)

    # STEP 3E: Rebalancing Recommendations
    print("\n" + "="*60)
    print("REBALANCING RECOMMENDATIONS")
    print("="*60)

    rebalance_df = generate_rebalancing_recommendations(portfolio, allocation_pivot)

    for _, row in rebalance_df.iterrows():
        print(f"\n{row['target']}:")
        print(f"  Current: {row['current_stock_pct']:.1f}% stocks, {row['current_bond_pct']:.1f}% bonds")
        print(f"  Target:  {row['target_stock_pct']:.1f}% stocks, {row['target_bond_pct']:.1f}% bonds")
        print(f"  Actions needed:")
        if row['stock_change_dollars'] < 0:
            print(f"    - SELL ${abs(row['stock_change_dollars']):,.2f} in stocks")
        else:
            print(f"    - BUY ${row['stock_change_dollars']:,.2f} in stocks")
        if row['bond_change_dollars'] < 0:
            print(f"    - SELL ${abs(row['bond_change_dollars']):,.2f} in bonds")
        else:
            print(f"    - BUY ${row['bond_change_dollars']:,.2f} in bonds")

    # Create summary chart
    create_summary_chart(portfolio, allocation_pivot)

    # Save data for report
    portfolio.to_csv('portfolio_with_analysis.csv', index=False)
    rebalance_df.to_csv('rebalancing_recommendations.csv', index=False)

    print("\n" + "="*60)
    print("Analysis complete! Generated files:")
    print("  - my_portfolio_historical.csv")
    print("  - portfolio_with_analysis.csv")
    print("  - rebalancing_recommendations.csv")
    print("  - asset_allocation_over_time.png")
    print("  - volatility_by_position.png")
    print("  - portfolio_drawdown.png")
    print("  - my_portfolio_summary.png")
    print("="*60)

if __name__ == "__main__":
    main()
