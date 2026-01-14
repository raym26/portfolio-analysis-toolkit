"""
Analyze portfolio volatility in CONTEXT - not just one year.

This helps distinguish:
- Temporary volatility (2025 tariff chaos)
- Structural volatility (portfolio too aggressive for retirement)
"""

from dotenv import load_dotenv
load_dotenv()
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def analyze_volatility_with_context():
    """
    Deep dive into volatility to understand if 2025 was an outlier
    or if your portfolio is structurally too volatile for retirement.
    """

    prompt = """
    I need to understand if my portfolio's 25% volatility in 2025 is concerning for retirement,
    or if it's just because 2025 was an unusually volatile year (tariff policy changes, etc.).

    Please analyze my portfolio data from data/my_portfolio_historical.csv:

    ANALYSIS 1: Multi-Period Volatility Comparison
    - Fetch 3-5 years of historical data (not just 2025)
    - Calculate rolling 12-month volatility over the entire period
    - Create a chart showing volatility over time
    - Was 2025 actually more volatile than other years?
    - Save as 'rolling_volatility_analysis.png'

    ANALYSIS 2: Compare to Market Benchmarks
    - Fetch S&P 500 (SPY) volatility for the same periods
    - Fetch 60/40 portfolio (60% SPY, 40% BND) volatility
    - Compare my portfolio's volatility to these benchmarks
    - Am I MORE volatile than the market, or just tracking it?
    - Create comparison chart: 'volatility_vs_benchmarks.png'

    ANALYSIS 3: Decompose Where Volatility Comes From
    - Calculate volatility contribution by position
    - Which specific holdings are driving volatility?
    - Is it concentrated stocks (AAPL, MSFT) or broad market exposure (VTI)?
    - Create bar chart: 'volatility_by_position.png'

    ANALYSIS 4: Rolling Beta Analysis
    - Calculate my portfolio's beta to S&P 500 over time
    - Beta > 1 = more volatile than market
    - Beta < 1 = less volatile than market
    - Has my beta changed over time?
    - Save as 'portfolio_beta_over_time.png'

    ANALYSIS 5: Regime Analysis
    - Break down performance by period:
      * Pre-2025 (before tariff volatility)
      * 2025 Q1-Q2 (peak tariff uncertainty)
      * 2025 Q3-Q4 (policy stabilization?)
    - Did volatility spike in specific periods?
    - Create timeline chart: 'volatility_by_regime.png'

    ANALYSIS 6: Scenario Testing
    - If 2025-level volatility (25%) continues, what could happen?
    - Show 95% confidence interval for 1-year returns
    - What's the worst-case scenario in a volatile market?
    - Can I afford a potential drawdown of X%?

    ANALYSIS 7: Structural vs Cyclical Assessment
    Generate a report 'volatility_context_report.md' answering:

    A. Is 25% volatility high because:
       - The market was volatile in 2025? (cyclical)
       - My portfolio is too aggressive? (structural)
       - I'm over-concentrated in volatile stocks? (structural)

    B. How does my volatility compare to:
       - S&P 500 alone
       - 60/40 retirement portfolio
       - 50/50 retirement portfolio
       - Age-appropriate target date fund

    C. What should I expect going forward:
       - If volatility normalizes to 15-18% (typical market)
       - If it stays at 25% (new normal?)
       - If we get another 2020-style crash (40%+ vol)

    D. Actionable recommendations:
       - Should I reduce equity exposure?
       - Should I reduce concentrated positions?
       - Or is my allocation fine, just unlucky timing?

    Please use yfinance to fetch multi-year data for SPY, BND, and my holdings.
    """

    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash"],
        permission_mode="acceptEdits",
        cwd=".",
    )

    print("\n" + "="*70)
    print("   VOLATILITY IN CONTEXT: IS 2025 AN OUTLIER?")
    print("="*70 + "\n")

    async for message in query(prompt=prompt, options=options):
        print(message)

    print("\n" + "="*70)
    print("Generated files:")
    print("  📊 rolling_volatility_analysis.png")
    print("  📊 volatility_vs_benchmarks.png")
    print("  📊 volatility_by_position.png")
    print("  📊 portfolio_beta_over_time.png")
    print("  📊 volatility_by_regime.png")
    print("  📄 volatility_context_report.md")
    print("="*70 + "\n")


async def quick_volatility_sanity_check():
    """
    Quick analysis: Compare my volatility to market benchmarks.
    """

    prompt = """
    Quick sanity check on my portfolio volatility:

    My portfolio had ~25% volatility in 2025.

    Please:
    1. Fetch S&P 500 (SPY) returns for 2025
    2. Calculate SPY's volatility in 2025
    3. Fetch Vanguard Balanced Index (VBAIX) or simulate 60/40 portfolio
    4. Calculate 60/40 volatility in 2025
    5. Compare to my 25%

    Questions to answer:
    - Was 25% high for 2025, or did everything have high volatility?
    - How much more volatile am I than a typical retirement portfolio?
    - Is the difference from my stock allocation or from concentrated positions?

    Create a simple bar chart comparing:
    - S&P 500 volatility 2025
    - 60/40 portfolio volatility 2025
    - My portfolio volatility 2025

    Save as 'volatility_comparison_2025.png'

    Use yfinance to fetch data.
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
    ║        UNDERSTANDING VOLATILITY IN CONTEXT                         ║
    ╚════════════════════════════════════════════════════════════════════╝

    You're right to question whether 25% volatility is:
    - Normal for 2025 (tariff chaos, policy volatility)
    - Abnormal for your portfolio composition

    Two options:

    1. COMPREHENSIVE ANALYSIS (Recommended)
       - Multi-year perspective
       - Compare to benchmarks
       - Regime analysis
       Run: analyze_volatility_with_context()

    2. QUICK SANITY CHECK
       - Just compare 2025 volatility to market
       - Fast answer
       Run: quick_volatility_sanity_check()

    """)

    # Choose one:
    asyncio.run(analyze_volatility_with_context())
    # asyncio.run(quick_volatility_sanity_check())
