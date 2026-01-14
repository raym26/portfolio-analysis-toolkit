#!/bin/bash
#
# Monthly Portfolio Review Script
# Analyzes M1 Finance play money portfolio
#
# Usage: ./monthly_review.sh
#

echo "========================================================================"
echo "           M1 FINANCE PORTFOLIO ANALYSIS"
echo "========================================================================"
echo ""
echo "Prerequisites:"
echo "  1. Export holdings from M1 Finance"
echo "  2. Save as: data/my_broker_export.csv"
echo ""
read -p "Have you updated data/my_broker_export.csv? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]
then
    echo "❌ Please export your holdings first and save as data/my_broker_export.csv"
    exit 1
fi

if [[ ! -f "data/my_broker_export.csv" ]]
then
    echo "❌ File not found: data/my_broker_export.csv"
    exit 1
fi

echo ""
echo "========================================================================"
echo "Step 1: Converting to Aggregate Format & Fetching S&P 500 Benchmark..."
echo "========================================================================"
python convert_holdings_to_aggregate.py

if [[ $? -ne 0 ]]
then
    echo "❌ Conversion failed. Check the output above."
    exit 1
fi

echo ""
echo "========================================================================"
echo "Step 2: Running Detailed Statistical Analysis..."
echo "========================================================================"
python portfolio_analysis.py

if [[ $? -ne 0 ]]
then
    echo "❌ Analysis failed. Check the output above."
    exit 1
fi

echo ""
echo "========================================================================"
echo "           ✅ ANALYSIS COMPLETE!"
echo "========================================================================"
echo ""
echo "📄 Generated Report:"
echo "   portfolio_analysis.md - Full statistical analysis"
echo ""
echo "📊 Generated Charts:"
echo "   cumulative_returns.png - Performance vs S&P 500"
echo "   monthly_returns.png - Month-by-month breakdown"
echo "   drawdown_chart.png - Maximum loss analysis"
echo "   returns_distribution.png - Statistical distribution"
echo ""
echo "🎯 Key Metrics to Review:"
echo "   • Total return vs S&P 500 (outperformance)"
echo "   • Volatility (annualized %)"
echo "   • Sharpe ratio (risk-adjusted returns)"
echo "   • Maximum drawdown (%)"
echo "   • Win rate (% of profitable days)"
echo ""
echo "📖 View report:"
echo "   cat portfolio_analysis.md | less"
echo ""
echo "🖼️  View charts:"
echo "   open cumulative_returns.png"
echo "   open monthly_returns.png"
echo "   open drawdown_chart.png"
echo "   open returns_distribution.png"
echo ""
echo "========================================================================"
