"""
Analyze a WEIGHTED portfolio with individual holdings.
This shows the type of analysis you need for retirement portfolios.
"""

from dotenv import load_dotenv
load_dotenv()
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def analyze_retirement_portfolio():
    """
    Comprehensive analysis of a portfolio with individual positions.
    This is what you should do with your actual retirement portfolio data.
    """

    prompt = """
    I have a retirement portfolio with individual holdings tracked in two CSV files:

    1. data/portfolio_holdings.csv - columns: date, ticker, asset_name, asset_type, shares, price, value
    2. data/portfolio_summary.csv - daily totals and position weights

    I'm near retirement and need to understand my risk exposure. Please analyze:

    ## 1. CONCENTRATION RISK (Critical for retirement!)
    - What percentage is in my largest single position?
    - Do I have too much in any one stock? (>10% is concerning)
    - Show me the top 5 positions by weight at the end

    ## 2. ASSET ALLOCATION
    - What's my current stock/bond split?
    - How has this allocation changed over time?
    - Create a chart showing stock vs bond allocation drift
    - Save as 'asset_allocation_drift.png'

    ## 3. POSITION-LEVEL PERFORMANCE
    - Which positions contributed most to my returns?
    - Which positions had the highest/lowest returns?
    - Create a bar chart showing return contribution by position
    - Save as 'position_contributions.png'

    ## 4. VOLATILITY BY HOLDING
    - Calculate the volatility (standard deviation of returns) for each position
    - Which positions are most/least volatile?
    - Is this appropriate for someone near retirement?

    ## 5. REBALANCING ANALYSIS
    - How much has each position drifted from its starting weight?
    - Which positions should I consider rebalancing?

    ## 6. RETIREMENT READINESS
    Based on this data:
    - Is my stock allocation too aggressive for near-retirement?
    - Are there any red flags in terms of concentration or volatility?
    - What should I be watching?

    Please create clear visualizations and save a summary report as 'retirement_portfolio_analysis.md'
    """

    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash"],
        permission_mode="acceptEdits",  # Auto-approve for smooth analysis
        cwd=".",
    )

    print("\n" + "="*70)
    print("   RETIREMENT PORTFOLIO WEIGHTED ANALYSIS")
    print("="*70 + "\n")

    async for message in query(prompt=prompt, options=options):
        print(message)

    print("\n" + "="*70)
    print("Analysis complete! Check the generated files:")
    print("  - retirement_portfolio_analysis.md")
    print("  - asset_allocation_drift.png")
    print("  - position_contributions.png")
    print("="*70 + "\n")


async def ask_specific_question():
    """
    Example of asking specific follow-up questions about your portfolio.
    Use this pattern to dig deeper into any concerns.
    """

    prompt = """
    Using data/portfolio_holdings.csv:

    I'm concerned about volatility. For each individual position in my portfolio:
    1. Calculate the 30-day rolling volatility
    2. Identify any periods where volatility spiked above normal
    3. Create a chart showing volatility by position over time
    4. Tell me which positions are the riskiest

    Save the chart as 'volatility_by_position.png'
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
    ║   WEIGHTED PORTFOLIO ANALYSIS FOR RETIREMENT PLANNING              ║
    ╚════════════════════════════════════════════════════════════════════╝

    This example shows how to analyze a portfolio with individual holdings,
    which is essential for:
    - Understanding concentration risk
    - Tracking asset allocation drift
    - Identifying positions that need rebalancing
    - Assessing retirement readiness

    Prerequisites:
    1. Run: python create_weighted_portfolio_data.py
    2. Ensure your ANTHROPIC_API_KEY is set in .env

    """)

    # Run the comprehensive analysis
    asyncio.run(analyze_retirement_portfolio())

    # To ask specific follow-up questions:
    # asyncio.run(ask_specific_question())
