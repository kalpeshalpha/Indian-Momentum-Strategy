# India Equity Momentum Strategy

A systematic momentum screener and backtest built on the NiftyMidSmall400 universe.

## Strategy Overview
- Universe: 373 stocks from the NiftyMidSmall400 index
- Filters: Relative strength, 52-week high proximity, volume confirmation
- Rebalancing: Monthly, equal weight, top 10 stocks

## Backtest Results (January 2021 – March 2025)
- Strategy return: 317.6%
- Benchmark return: 63.7%
- Win rate vs benchmark: 56.9%
- Average monthly return: 3.1%
- Sharpe ratio: 1.46
- Max drawdown: -24.3%
- T-statistic: 2.37 | P-value: 0.022
- Statistically significant at 95% confidence level

## Tools
- Python, pandas, numpy, yfinance, matplotlib, scipy

## Known Limitations
- Survivorship bias: today's constituent list used for historical test
- No transaction costs deducted
- Rules-based backtest, not formally hypothesis tested prior to t-test
