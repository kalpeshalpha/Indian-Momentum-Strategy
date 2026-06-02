# India Equity Momentum Strategy

A systematic momentum screener and backtest built on the NiftyMidSmall400 universe.

## Strategy Overview
- Universe: 373 stocks from the NiftyMidSmall400 index
- Filters: Relative strength, 52-week high proximity, volume confirmation
- Rebalancing: Monthly, equal weight, top 10 stocks

## Backtest Results

| Metric | In-Sample (2019-2022) | Out-of-Sample (2023-2025) | Full Period (2021-2025) |
|---|---|---|---|
| Strategy Return | 238.6% | 126.3% | 317.6% |
| Benchmark Return | 66.4% | 35.8% | 63.7% |
| Sharpe Ratio | 1.25 | 1.48 | 1.46 |
| Win Rate | 56.5% | 63.0% | 56.9% |
| Max Drawdown | -26.8% | -24.8% | -24.3% |
| P-value | 0.0625 | 0.0616 | 0.022 |
| Months Simulated | 46 | 27 | 51 |

## Statistical Significance
Full period t-statistic: 2.37 | P-value: 0.022 — significant at 95% confidence level
In-sample and out-of-sample p-values approach significance at 90% confidence level given smaller sample sizes

## Known Limitations
- Survivorship bias: today's constituent list used for historical test
- No transaction costs deducted
- In-sample and out-of-sample p-values limited by sample size

## Tools
- Python, pandas, numpy, yfinance, matplotlib, scipy
