# Changelog

All notable changes to the Portfolio Analysis Toolkit.

## [1.0] - 2026-01-13

### Added - Core Features
- **Automated monthly review workflow** via `monthly_review.sh`
- **Statistical analysis engine** (`portfolio_analysis.py`) with comprehensive metrics:
  - Total return & annualized return calculations
  - Sharpe ratio (risk-adjusted returns)
  - Maximum drawdown analysis
  - Win rate and average win/loss tracking
  - Best/worst day and month identification
  - Monthly returns breakdown
- **Real S&P 500 benchmark comparison** via yfinance integration
- **Four visualization charts:**
  - Cumulative returns vs S&P 500
  - Monthly returns bar chart
  - Drawdown timeline chart
  - Returns distribution histogram + box plot
- **Broker data conversion** (`convert_holdings_to_aggregate.py`)
  - Accepts standard broker CSV exports (M1 Finance, Fidelity, Schwab, etc.)
  - Automatically fetches historical S&P 500 data for benchmarking
  - Handles date normalization and missing data

### Added - Advanced Analysis (Optional)
- **AI-powered retirement portfolio analysis** (`analyze_my_broker_export.py`)
  - Concentration risk assessment
  - Asset allocation analysis
  - Rebalancing recommendations
  - Retirement readiness scoring
- **Volatility context analysis** (`analyze_volatility_context.py`)
  - Multi-year volatility comparison
  - Market vs portfolio-specific volatility decomposition
  - Regime analysis (cyclical vs structural volatility)
- **Weighted portfolio analysis** (`analyze_weighted_portfolio.py`)
  - Position-level contribution analysis
  - Sector allocation breakdown
  - Correlation analysis

### Added - Sample Data & Testing
- Sample data generators for testing:
  - `create_weighted_portfolio_data.py` - Multi-holding sample portfolio
  - `create_sample_data.py` - Simple aggregate portfolio
- Example broker export (`example_broker_export.csv`)

### Added - Documentation
- **Comprehensive README** with:
  - Quick start guide
  - File structure documentation
  - Metric explanations
  - Monthly workflow instructions
  - Troubleshooting guide
  - Example analysis walkthrough
- **Retirement portfolio guide** (`RETIREMENT_PORTFOLIO_GUIDE.md`)
  - Data formatting instructions
  - Broker export guides (Fidelity, Schwab, Vanguard)
  - Retirement-specific metrics explanation
  - Risk management guidelines

### Technical Details
- Python 3.x compatible
- Dependencies: pandas, numpy, matplotlib, seaborn, yfinance, claude-agent-sdk
- Modular architecture - core analysis is pure Python, advanced features use AI
- Error handling for missing data and network issues
- Forward-fill for benchmark data gaps (weekends/holidays)

### Design Decisions
- **Separated play money from retirement analysis** - Core workflow focuses on performance metrics, not retirement planning
- **Real benchmarks over synthetic data** - Uses actual S&P 500 historical data via yfinance
- **Deterministic core with AI optional** - Monthly review runs fast without API calls; AI analysis available when needed
- **Visualization-first** - Four charts provide quick visual assessment before diving into numbers
- **Broker-agnostic** - Accepts any CSV format with ticker, shares, price, value columns

### Use Case
Built for active investors managing a "play money" portfolio who want:
- Performance tracking vs S&P 500
- Statistical validation of investment decisions
- Risk metrics beyond broker dashboards
- Monthly accountability and trend analysis

### What This Release Enables
1. Export holdings from broker → Run `./monthly_review.sh` → Get comprehensive analysis in 2-5 minutes
2. Answer questions like:
   - Am I beating the market?
   - Is my volatility justified by returns?
   - What was my worst drawdown?
   - Do I have more winning or losing days?
   - How do my returns distribute statistically?
3. Track performance over time with monthly snapshots
4. Make data-driven decisions about position sizing and risk management

---

## Future Considerations (Not in v1.0)

Potential enhancements for future versions:
- Historical tracking across multiple months (trend analysis)
- Sector allocation breakdown
- Position-level attribution (which holdings contributed most)
- Tax-loss harvesting opportunities identification
- Correlation matrix between holdings
- Monte Carlo simulations for future projections
- Integration with broker APIs (live data)
- Web dashboard for visualization
- Email/Slack notifications with monthly summaries

---

**Version 1.0** represents a complete, functional toolkit for monthly portfolio performance analysis with professional-grade statistical metrics and visualizations.
