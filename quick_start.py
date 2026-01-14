"""
Quick Start: Claude Agent SDK for Portfolio Analysis
Simple example to get you up and running quickly.
"""

from dotenv import load_dotenv
load_dotenv()  # Loads the .env file
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def quick_start_example():
    """
    The simplest possible example - ask Claude to analyze data.
    The agent will autonomously figure out what to do.
    """
    
    prompt = """
    I have portfolio data in data/portfolio.csv with columns: date, daily_return, portfolio_value, benchmark_value.
    
    Please:
    1. Load and examine the data
    2. Calculate the total return and Sharpe ratio
    3. Create a simple line chart showing portfolio_value over time
    4. Save the chart as 'portfolio_performance.png'
    """
    
    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Bash"],  # Let it read files and run Python
        permission_mode="acceptEdits",  # Don't prompt for every action
        cwd=".",  # Work in current directory
    )
    
    print("Starting analysis...")
    print("-" * 60)
    
    async for message in query(prompt=prompt, options=options):
        # The agent streams its thoughts and actions
        print(message)
    
    print("-" * 60)
    print("Done! Check for portfolio_performance.png")


async def interactive_example():
    """
    Multi-turn conversation where you can ask follow-up questions.
    """
    from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions
    
    async with ClaudeSDKClient(
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Write", "Bash"],
            permission_mode="acceptEdits"
        )
    ) as client:
        
        # First query
        print("\n📊 First query: Analyze the data")
        await client.query("Load data/portfolio.csv and tell me the basic statistics")
        
        async for msg in client.receive_response():
            print(msg)
        
        # Follow-up query (agent remembers context from first query)
        print("\n📈 Follow-up: Create visualization")
        await client.query("Now create a chart comparing portfolio vs benchmark performance")
        
        async for msg in client.receive_response():
            print(msg)
        
        # Another follow-up
        print("\n💡 Third query: Generate insights")
        await client.query("What are the 3 most important insights from this data?")
        
        async for msg in client.receive_response():
            print(msg)


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║   Claude Agent SDK - Portfolio Analysis Quick Start     ║
    ╚══════════════════════════════════════════════════════════╝
    
    Make sure you have:
    1. Installed the SDK: pip install claude-agent-sdk
    2. Set your API key: export ANTHROPIC_API_KEY=your_key
    3. Created sample data: python create_sample_data.py
    
    """)
    
    # Run the simple example
    asyncio.run(quick_start_example())
    
    # To try the interactive example, uncomment:
    # asyncio.run(interactive_example())
