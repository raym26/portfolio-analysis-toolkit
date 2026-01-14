#!/usr/bin/env python3
"""
Comprehensive Portfolio Analysis
Analyzes portfolio performance with statistical metrics and visualizations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style for professional visualizations
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Read the data
print("Loading portfolio data...")
df = pd.read_csv('./data/portfolio.csv')
df['date'] = pd.to_datetime(df['date'])
df = df.sort_values('date').reset_index(drop=True)

print(f"Data loaded: {len(df)} trading days from {df['date'].min().date()} to {df['date'].max().date()}")

# ==============================================================================
# STATISTICAL ANALYSIS
# ==============================================================================

print("\n" + "="*80)
print("CALCULATING KEY METRICS")
print("="*80)

# Calculate cumulative returns
df['cumulative_return'] = (1 + df['daily_return']).cumprod() - 1
df['benchmark_cumulative_return'] = (df['benchmark_value'] / df['benchmark_value'].iloc[0]) - 1

# Total Return
total_return = (df['portfolio_value'].iloc[-1] / df['portfolio_value'].iloc[0]) - 1
benchmark_total_return = (df['benchmark_value'].iloc[-1] / df['benchmark_value'].iloc[0]) - 1

# Annualized Return (assuming ~252 trading days per year)
days = len(df)
years = days / 252
annualized_return = (1 + total_return) ** (1/years) - 1
benchmark_annualized_return = (1 + benchmark_total_return) ** (1/years) - 1

# Volatility (annualized)
volatility = df['daily_return'].std() * np.sqrt(252)
benchmark_volatility = ((df['benchmark_value'].pct_change().dropna()).std() * np.sqrt(252))

# Sharpe Ratio (assuming 0% risk-free rate)
sharpe_ratio = annualized_return / volatility if volatility != 0 else 0
benchmark_sharpe = benchmark_annualized_return / benchmark_volatility if benchmark_volatility != 0 else 0

# Maximum Drawdown
cummax = df['portfolio_value'].cummax()
drawdown = (df['portfolio_value'] - cummax) / cummax
max_drawdown = drawdown.min()
max_drawdown_date = df.loc[drawdown.idxmin(), 'date']

# Benchmark max drawdown
benchmark_cummax = df['benchmark_value'].cummax()
benchmark_drawdown = (df['benchmark_value'] - benchmark_cummax) / benchmark_cummax
benchmark_max_drawdown = benchmark_drawdown.min()

df['drawdown'] = drawdown
df['benchmark_drawdown'] = benchmark_drawdown

# Best and Worst Days
best_day = df.loc[df['daily_return'].idxmax()]
worst_day = df.loc[df['daily_return'].idxmin()]

# Monthly statistics
df['year_month'] = df['date'].dt.to_period('M')
monthly_returns = df.groupby('year_month')['daily_return'].apply(lambda x: (1 + x).prod() - 1)

# Winning/Losing days
winning_days = (df['daily_return'] > 0).sum()
losing_days = (df['daily_return'] < 0).sum()
win_rate = winning_days / len(df) * 100

# Average win/loss
avg_win = df[df['daily_return'] > 0]['daily_return'].mean()
avg_loss = df[df['daily_return'] < 0]['daily_return'].mean()

# Consecutive wins/losses
def max_consecutive(series, condition):
    """Calculate maximum consecutive occurrences of a condition"""
    streaks = (series != condition).cumsum()[series == condition]
    if len(streaks) == 0:
        return 0
    return streaks.value_counts().max()

max_win_streak = max_consecutive(df['daily_return'] > 0, True)
max_loss_streak = max_consecutive(df['daily_return'] < 0, True)

print(f"\n✓ Calculated {len(df)} days of performance metrics")
print(f"✓ Analyzed {len(monthly_returns)} months of data")

# ==============================================================================
# VISUALIZATIONS
# ==============================================================================

print("\n" + "="*80)
print("GENERATING VISUALIZATIONS")
print("="*80)

# 1. Cumulative Returns Over Time
print("\n1. Creating cumulative returns chart...")
fig, ax = plt.subplots(figsize=(14, 7))
ax.plot(df['date'], df['cumulative_return'] * 100, label='Portfolio', linewidth=2, color='#2E86AB')
ax.plot(df['date'], df['benchmark_cumulative_return'] * 100, label='Benchmark',
        linewidth=2, color='#A23B72', alpha=0.7, linestyle='--')
ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
ax.set_xlabel('Date', fontsize=12, fontweight='bold')
ax.set_ylabel('Cumulative Return (%)', fontsize=12, fontweight='bold')
ax.set_title('Portfolio vs Benchmark: Cumulative Returns Over Time', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper left', fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('cumulative_returns.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Saved: cumulative_returns.png")

# 2. Monthly Returns Bar Chart
print("\n2. Creating monthly returns bar chart...")
fig, ax = plt.subplots(figsize=(16, 7))
monthly_returns_pct = monthly_returns * 100
colors = ['#06A77D' if x > 0 else '#D72638' for x in monthly_returns_pct]
bars = ax.bar(range(len(monthly_returns_pct)), monthly_returns_pct, color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
ax.axhline(y=0, color='black', linestyle='-', linewidth=1)
ax.set_xlabel('Month', fontsize=12, fontweight='bold')
ax.set_ylabel('Monthly Return (%)', fontsize=12, fontweight='bold')
ax.set_title('Monthly Returns Distribution', fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(range(len(monthly_returns_pct)))
ax.set_xticklabels([str(x) for x in monthly_returns_pct.index], rotation=45, ha='right')
ax.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('monthly_returns.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Saved: monthly_returns.png")

# 3. Drawdown Chart
print("\n3. Creating drawdown chart...")
fig, ax = plt.subplots(figsize=(14, 7))
ax.fill_between(df['date'], df['drawdown'] * 100, 0, color='#D72638', alpha=0.3, label='Portfolio Drawdown')
ax.plot(df['date'], df['drawdown'] * 100, color='#D72638', linewidth=1.5, label='Portfolio')
ax.plot(df['date'], df['benchmark_drawdown'] * 100, color='#A23B72', linewidth=1.5,
        alpha=0.7, linestyle='--', label='Benchmark')
ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
ax.set_xlabel('Date', fontsize=12, fontweight='bold')
ax.set_ylabel('Drawdown (%)', fontsize=12, fontweight='bold')
ax.set_title('Portfolio Drawdown Analysis', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='lower left', fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('drawdown_chart.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Saved: drawdown_chart.png")

# 4. Returns Distribution Histogram
print("\n4. Creating returns distribution histogram...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Histogram
ax1.hist(df['daily_return'] * 100, bins=50, color='#2E86AB', alpha=0.7, edgecolor='black', linewidth=0.5)
ax1.axvline(x=df['daily_return'].mean() * 100, color='#D72638', linestyle='--', linewidth=2, label=f'Mean: {df["daily_return"].mean()*100:.3f}%')
ax1.axvline(x=0, color='gray', linestyle='-', linewidth=1, alpha=0.5)
ax1.set_xlabel('Daily Return (%)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Frequency', fontsize=12, fontweight='bold')
ax1.set_title('Distribution of Daily Returns', fontsize=13, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3, axis='y')

# Box plot
bp = ax2.boxplot([df['daily_return'] * 100], vert=True, patch_artist=True, widths=0.5,
                  boxprops=dict(facecolor='#2E86AB', alpha=0.7),
                  medianprops=dict(color='#D72638', linewidth=2),
                  whiskerprops=dict(linewidth=1.5),
                  capprops=dict(linewidth=1.5))
ax2.axhline(y=0, color='gray', linestyle='-', linewidth=1, alpha=0.5)
ax2.set_ylabel('Daily Return (%)', fontsize=12, fontweight='bold')
ax2.set_title('Daily Returns Box Plot', fontsize=13, fontweight='bold')
ax2.set_xticklabels(['Portfolio'])
ax2.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('returns_distribution.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Saved: returns_distribution.png")

# ==============================================================================
# GENERATE MARKDOWN REPORT
# ==============================================================================

print("\n" + "="*80)
print("GENERATING MARKDOWN REPORT")
print("="*80)

report = f"""# Portfolio Analysis Report

**Analysis Date:** {datetime.now().strftime('%B %d, %Y')}
**Analysis Period:** {df['date'].min().strftime('%B %d, %Y')} to {df['date'].max().strftime('%B %d, %Y')}
**Total Trading Days:** {len(df)}

---

## Executive Summary

This portfolio has generated a **{total_return*100:+.2f}%** total return over the analysis period ({years:.2f} years), with an annualized return of **{annualized_return*100:+.2f}%**. The portfolio {'outperformed' if total_return > benchmark_total_return else 'underperformed'} the benchmark by **{(total_return - benchmark_total_return)*100:+.2f}%**.

### Key Highlights

- **Risk-Adjusted Performance:** Sharpe Ratio of {sharpe_ratio:.2f}
- **Volatility:** {volatility*100:.2f}% annualized standard deviation
- **Maximum Drawdown:** {max_drawdown*100:.2f}% (occurred on {max_drawdown_date.strftime('%B %d, %Y')})
- **Win Rate:** {win_rate:.1f}% of trading days were profitable

---

## Performance Metrics

### Returns Analysis

| Metric | Portfolio | Benchmark | Difference |
|--------|-----------|-----------|------------|
| **Total Return** | {total_return*100:+.2f}% | {benchmark_total_return*100:+.2f}% | {(total_return - benchmark_total_return)*100:+.2f}% |
| **Annualized Return** | {annualized_return*100:+.2f}% | {benchmark_annualized_return*100:+.2f}% | {(annualized_return - benchmark_annualized_return)*100:+.2f}% |
| **Cumulative Return** | {df['cumulative_return'].iloc[-1]*100:+.2f}% | {df['benchmark_cumulative_return'].iloc[-1]*100:+.2f}% | {(df['cumulative_return'].iloc[-1] - df['benchmark_cumulative_return'].iloc[-1])*100:+.2f}% |

### Risk Metrics

| Metric | Portfolio | Benchmark |
|--------|-----------|-----------|
| **Annualized Volatility** | {volatility*100:.2f}% | {benchmark_volatility*100:.2f}% |
| **Sharpe Ratio** | {sharpe_ratio:.3f} | {benchmark_sharpe:.3f} |
| **Maximum Drawdown** | {max_drawdown*100:.2f}% | {benchmark_max_drawdown*100:.2f}% |
| **Max Drawdown Date** | {max_drawdown_date.strftime('%B %d, %Y')} | - |

### Trading Statistics

| Metric | Value |
|--------|-------|
| **Winning Days** | {winning_days} ({win_rate:.1f}%) |
| **Losing Days** | {losing_days} ({100-win_rate:.1f}%) |
| **Average Win** | {avg_win*100:+.3f}% |
| **Average Loss** | {avg_loss*100:.3f}% |
| **Win/Loss Ratio** | {abs(avg_win/avg_loss):.2f}x |
| **Max Consecutive Wins** | {max_win_streak} days |
| **Max Consecutive Losses** | {max_loss_streak} days |

### Best and Worst Days

| Event | Date | Daily Return | Portfolio Value |
|-------|------|--------------|-----------------|
| **Best Day** | {best_day['date'].strftime('%B %d, %Y')} | {best_day['daily_return']*100:+.2f}% | ${best_day['portfolio_value']:,.2f} |
| **Worst Day** | {worst_day['date'].strftime('%B %d, %Y')} | {worst_day['daily_return']*100:.2f}% | ${worst_day['portfolio_value']:,.2f} |

### Monthly Performance Summary

| Statistic | Value |
|-----------|-------|
| **Average Monthly Return** | {monthly_returns.mean()*100:+.2f}% |
| **Best Month** | {monthly_returns.max()*100:+.2f}% ({monthly_returns.idxmax()}) |
| **Worst Month** | {monthly_returns.min()*100:.2f}% ({monthly_returns.idxmin()}) |
| **Positive Months** | {(monthly_returns > 0).sum()} of {len(monthly_returns)} ({(monthly_returns > 0).sum()/len(monthly_returns)*100:.1f}%) |
| **Monthly Volatility** | {monthly_returns.std()*100:.2f}% |

---

## Notable Observations

### Performance Trends

1. **Overall Trajectory:** The portfolio {'demonstrated strong growth' if total_return > 0 else 'experienced challenges'} over the analysis period, with a total return of {total_return*100:+.2f}%.

2. **Volatility Profile:** With an annualized volatility of {volatility*100:.2f}%, the portfolio exhibits {'moderate' if volatility < 0.20 else 'high' if volatility < 0.35 else 'very high'} risk characteristics.

3. **Consistency:** The portfolio had {winning_days} winning days out of {len(df)} total trading days ({win_rate:.1f}% win rate), indicating {'strong' if win_rate > 55 else 'moderate' if win_rate > 50 else 'challenging'} consistency.

4. **Risk-Adjusted Returns:** The Sharpe ratio of {sharpe_ratio:.2f} suggests {'excellent' if sharpe_ratio > 2 else 'good' if sharpe_ratio > 1 else 'moderate' if sharpe_ratio > 0.5 else 'poor'} risk-adjusted performance.

### Relative Performance

- The portfolio {'outperformed' if total_return > benchmark_total_return else 'underperformed'} the benchmark by {abs(total_return - benchmark_total_return)*100:.2f} percentage points
- {'Higher' if volatility > benchmark_volatility else 'Lower'} volatility compared to benchmark ({volatility*100:.2f}% vs {benchmark_volatility*100:.2f}%)
- {'Better' if sharpe_ratio > benchmark_sharpe else 'Worse'} risk-adjusted returns (Sharpe: {sharpe_ratio:.2f} vs {benchmark_sharpe:.2f})

### Drawdown Analysis

The maximum drawdown of {max_drawdown*100:.2f}% occurred on {max_drawdown_date.strftime('%B %d, %Y')}. This represents the largest peak-to-trough decline during the analysis period. {'This is within acceptable ranges for the asset class.' if abs(max_drawdown) < 0.25 else 'This significant drawdown warrants careful monitoring.' if abs(max_drawdown) < 0.35 else 'This substantial drawdown indicates high risk exposure.'}

---

## Risk Assessment

### Risk Level: {'🟢 LOW' if volatility < 0.15 else '🟡 MODERATE' if volatility < 0.25 else '🟠 ELEVATED' if volatility < 0.35 else '🔴 HIGH'}

**Key Risk Factors:**

1. **Volatility Risk:** {'Low to moderate volatility suggests stable returns.' if volatility < 0.20 else 'Elevated volatility indicates potential for significant value fluctuations.' if volatility < 0.30 else 'High volatility presents substantial risk of large losses.'}

2. **Drawdown Risk:** The maximum drawdown of {max_drawdown*100:.2f}% {'is manageable' if abs(max_drawdown) < 0.20 else 'requires attention' if abs(max_drawdown) < 0.30 else 'is significant and concerning'}.

3. **Consistency Risk:** With a {win_rate:.1f}% win rate and average win/loss ratio of {abs(avg_win/avg_loss):.2f}x, the portfolio shows {'strong' if win_rate > 55 and abs(avg_win/avg_loss) > 1.5 else 'moderate' if win_rate > 50 else 'weak'} consistency.

### Recommendations

1. **Diversification:** {'Portfolio appears reasonably diversified.' if abs(max_drawdown) < 0.25 else 'Consider enhancing diversification to reduce drawdown risk.'}

2. **Risk Management:** {'Current risk levels are appropriate.' if volatility < 0.25 else 'Review position sizing and consider implementing tighter risk controls.'}

3. **Performance Monitoring:** {'Continue monitoring with quarterly reviews.' if sharpe_ratio > 1 else 'Implement more frequent performance reviews to identify early warning signs.'}

---

## Visualizations

The following charts provide detailed visual analysis of the portfolio performance:

1. **cumulative_returns.png** - Shows the cumulative return progression compared to benchmark
2. **monthly_returns.png** - Displays monthly return patterns and seasonality
3. **drawdown_chart.png** - Illustrates peak-to-trough declines over time
4. **returns_distribution.png** - Presents the statistical distribution of daily returns

---

## Methodology

**Data Source:** Portfolio daily returns and values from {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}

**Calculations:**
- Annualized returns assume 252 trading days per year
- Volatility is calculated as standard deviation of daily returns, annualized
- Sharpe ratio assumes 0% risk-free rate
- Maximum drawdown is the largest peak-to-trough decline in portfolio value

**Tools Used:** Python 3, pandas, numpy, matplotlib, seaborn

---

*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

# Write report to file
with open('portfolio_analysis.md', 'w') as f:
    f.write(report)

print("\n   ✓ Saved: portfolio_analysis.md")

# ==============================================================================
# SUMMARY OUTPUT
# ==============================================================================

print("\n" + "="*80)
print("ANALYSIS COMPLETE")
print("="*80)
print(f"""
📊 PORTFOLIO PERFORMANCE SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Total Return:           {total_return*100:>8.2f}%
Annualized Return:      {annualized_return*100:>8.2f}%
Volatility (Annual):    {volatility*100:>8.2f}%
Sharpe Ratio:           {sharpe_ratio:>8.2f}
Maximum Drawdown:       {max_drawdown*100:>8.2f}%

Benchmark Return:       {benchmark_total_return*100:>8.2f}%
Outperformance:         {(total_return - benchmark_total_return)*100:>8.2f}%

Win Rate:               {win_rate:>8.1f}%
Best Day:               {best_day['daily_return']*100:>8.2f}% on {best_day['date'].strftime('%Y-%m-%d')}
Worst Day:              {worst_day['daily_return']*100:>8.2f}% on {worst_day['date'].strftime('%Y-%m-%d')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 OUTPUT FILES GENERATED:
   ✓ portfolio_analysis.md      - Comprehensive markdown report
   ✓ cumulative_returns.png     - Cumulative returns visualization
   ✓ monthly_returns.png        - Monthly performance bar chart
   ✓ drawdown_chart.png         - Drawdown analysis chart
   ✓ returns_distribution.png   - Returns distribution histogram

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("\n✅ Portfolio analysis completed successfully!\n")
