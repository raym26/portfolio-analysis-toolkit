"""
Portfolio Analysis Agent - Using Claude Agent SDK
This agent autonomously analyzes trading data, creates visualizations, and generates reports.
"""

from dotenv import load_dotenv
load_dotenv()  # Loads the .env file

import asyncio
from pathlib import Path
from claude_agent_sdk import query, ClaudeAgentOptions

async def analyze_portfolio(data_path: str):
    """
    Agent that analyzes portfolio/trading data and generates a comprehensive report.
    
    The agent will:
    1. Discover and read data files
    2. Perform statistical analysis
    3. Create visualizations (returns, drawdowns, etc.)
    4. Generate a summary report
    """
    
    prompt = f"""
    Analyze the portfolio data in {data_path}.
    
    Please perform a comprehensive analysis:
    
    1. DATA DISCOVERY
       - Find all CSV files in the directory
       - Examine the structure and columns
       - Identify what data we're working with
    
    2. STATISTICAL ANALYSIS
       - Calculate key metrics: total return, annualized return, volatility, Sharpe ratio
       - Identify best and worst performing periods
       - Calculate maximum drawdown
       - Compute monthly/yearly statistics
    
    3. VISUALIZATIONS
       Create the following charts as PNG files:
       - Cumulative returns over time
       - Monthly returns bar chart
       - Drawdown chart
       - Returns distribution histogram
    
    4. SUMMARY REPORT
       Write a markdown file (portfolio_analysis.md) with:
       - Executive summary of performance
       - Key metrics table
       - Notable observations
       - Risk assessment
    
    Use pandas for data manipulation and matplotlib/seaborn for visualizations.
    Make sure all charts are publication-quality with proper labels and titles.
    """
    
    options = ClaudeAgentOptions(
        # Allow the agent to read files, run bash commands, and write files
        allowed_tools=["Read", "Write", "Bash", "Glob", "Grep"],
        
        # Set the working directory
        cwd=str(Path(data_path).parent),
        
        # Use Sonnet 4.5 for best performance
        model="claude-sonnet-4-5-20250929",
        
        # Auto-approve file edits to avoid constant prompts during development
        permission_mode="acceptEdits",
        
        # Allow up to 100 turns for complex analysis
        max_turns=100,
        
        # System prompt to guide behavior
        system_prompt="""You are an expert quantitative analyst specializing in portfolio analysis.
        You write clean, well-documented Python code using pandas and matplotlib.
        Always verify your calculations and create professional-quality visualizations."""
    )
    
    print("🚀 Starting portfolio analysis agent...")
    print("=" * 60)
    
    async for message in query(prompt=prompt, options=options):
        # Stream the agent's thoughts and actions
        if hasattr(message, 'type'):
            if message.type == 'text':
                print(f"\n💭 Claude: {message.text}")
            elif message.type == 'tool_use':
                print(f"\n🔧 Using tool: {message.name}")
                if hasattr(message, 'input'):
                    print(f"   Input: {str(message.input)[:100]}...")
        else:
            print(message)
    
    print("\n" + "=" * 60)
    print("✅ Analysis complete!")


async def portfolio_with_custom_tools():
    """
    More advanced example: Add custom tools for specific portfolio operations.
    """
    from claude_agent_sdk import ClaudeSDKClient, tool, create_sdk_mcp_server
    
    # Define a custom tool for fetching real-time market data
    @tool(
        "fetch_market_data",
        "Fetch current market data for a ticker symbol",
        {"ticker": str, "days": int}
    )
    async def fetch_market_data(args):
        ticker = args.get("ticker", "SPY")
        days = args.get("days", 30)
        
        # In production, this would call a real API (Yahoo Finance, Alpha Vantage, etc.)
        return {
            "content": [{
                "type": "text",
                "text": f"Market data for {ticker} (last {days} days) would be fetched from API here."
            }]
        }
    
    # Define a tool for portfolio optimization
    @tool(
        "optimize_portfolio",
        "Calculate optimal portfolio weights using mean-variance optimization",
        {"returns_data": str, "risk_free_rate": float}
    )
    async def optimize_portfolio(args):
        return {
            "content": [{
                "type": "text",
                "text": "Portfolio optimization calculations would run here using scipy.optimize"
            }]
        }
    
    # Create MCP server with custom tools
    mcp_server = create_sdk_mcp_server(
        name="portfolio_tools",
        version="1.0.0",
        tools=[fetch_market_data, optimize_portfolio]
    )
    
    # Use the client for multi-turn interaction
    async with ClaudeSDKClient(
        options=ClaudeAgentOptions(
            mcp_servers=[mcp_server],
            allowed_tools=["Read", "Write", "Bash"],
            model="claude-sonnet-4-5-20250929"
        )
    ) as client:
        
        # Initial query
        await client.query("Analyze my portfolio and suggest optimizations")
        
        async for msg in client.receive_response():
            print(msg)
        
        # Follow-up query in same session (maintains context)
        await client.query("Now compare this to an equal-weight SPY strategy")
        
        async for msg in client.receive_response():
            print(msg)


async def trading_strategy_backtester():
    """
    Example: Agent that backtests a trading strategy.
    """
    
    prompt = """
    Create a complete backtesting framework for a simple moving average crossover strategy.
    
    Requirements:
    1. Generate sample price data or use existing data
    2. Implement the strategy logic (SMA 50/200 crossover)
    3. Calculate returns, drawdowns, and key metrics
    4. Create visualization of trades and equity curve
    5. Compare to buy-and-hold benchmark
    6. Write results to a report
    
    Make the code modular and well-documented so it can be reused for other strategies.
    """
    
    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash", "Glob"],
        permission_mode="acceptEdits",
        system_prompt="You are an expert in algorithmic trading and backtesting systems."
    )
    
    print("🎯 Building trading strategy backtester...")
    
    async for message in query(prompt=prompt, options=options):
        print(message)


# Example usage
if __name__ == "__main__":
    # Example 1: Basic portfolio analysis
    # Assumes you have trading data in ./data/portfolio.csv
    asyncio.run(analyze_portfolio("./data"))
    
    # Example 2: With custom tools (uncomment to try)
    # asyncio.run(portfolio_with_custom_tools())
    
    # Example 3: Strategy backtester (uncomment to try)
    # asyncio.run(trading_strategy_backtester())
