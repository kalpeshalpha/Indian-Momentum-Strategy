# Updated with out of sample test results
import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt

# Load universe
df = pd.read_csv('/Users/kalpeshshah/Downloads/ind_niftymidsmallcap400list.csv')
df['Ticker'] = df['Symbol'] + '.NS'
tickers = df['Ticker'].tolist()

# Define backtest period
start_date = '2021-01-01'
end_date = '2025-05-01'

# Download all price data upfront for the full period
print("Downloading price data for full backtest period... this will take a few minutes")
raw = yf.download(tickers, start=start_date, end=end_date, auto_adjust=True)
prices = raw['Close']
volume = raw['Volume']

print(f"Data downloaded: {prices.shape[0]} trading days, {prices.shape[1]} stocks")
# Clean up stocks with no data
prices = prices.dropna(axis=1, how='all')
volume = volume.dropna(axis=1, how='all')
print(f"Stocks with valid data: {prices.shape[1]}")
# Generate monthly rebalance dates
monthly_dates = pd.date_range(start=start_date, end=end_date, freq='MS')
monthly_dates = [d for d in monthly_dates if d in prices.index or 
                 prices.index[prices.index >= d].shape[0] > 0]

# Store results
portfolio_returns = []
benchmark_returns = []
dates_used = []

print(f"Running backtest across {len(monthly_dates)} monthly periods...")
# Backtest loop
for i in range(len(monthly_dates) - 1):
    if monthly_dates[i] < pd.Timestamp('2023-01-01'):
        continue
    start = monthly_dates[i]
    end = monthly_dates[i + 1]
    
    # Get the nearest available trading day
    available_dates = prices.index[prices.index >= start]
    if len(available_dates) == 0:
        continue
    current_date = available_dates[0]
    
    # Get data up to current date
    hist_prices = prices.loc[:current_date]
    hist_volume = volume.loc[:current_date]
    
    if len(hist_prices) < 252:
        continue
    
    # Relative strength — 6 month return vs universe average
    returns_6m = hist_prices.iloc[-1] / hist_prices.iloc[-126] - 1
    benchmark_6m = returns_6m.mean()
    rs = returns_6m - benchmark_6m
    rs_positive = rs[rs > 0]
    
    if len(rs_positive) == 0:
        continue
    
    # 52 week high filter
    high_52w = hist_prices.iloc[-252:].max()
    current_price = hist_prices.iloc[-1]
    pct_from_high = (current_price - high_52w) / high_52w
    near_high = pct_from_high[rs_positive.index][pct_from_high[rs_positive.index] >= -0.10]
    
    if len(near_high) == 0:
        continue
    
    # Volume filter
    avg_vol_50d = hist_volume.iloc[-50:].mean()
    avg_vol_5d = hist_volume.iloc[-5:].mean()
    vol_ratio = avg_vol_5d / avg_vol_50d
    vol_ratio_filtered = vol_ratio[near_high.index]
    high_volume = vol_ratio_filtered[vol_ratio_filtered >= 1.2]
    
    if len(high_volume) == 0:
        continue
    
    # Select top 10 by relative strength
    selected = rs[high_volume.index].sort_values(ascending=False).head(10)
    
    # Calculate next month return for selected stocks
    next_available = prices.index[prices.index >= end]
    if len(next_available) == 0:
        continue
    next_date = next_available[0]
    
    next_prices = prices.loc[next_date, selected.index]
    curr_prices = prices.loc[current_date, selected.index]
    
    stock_returns = (next_prices - curr_prices) / curr_prices
    portfolio_return = stock_returns.mean()
    
    # Benchmark return
    benchmark_return = (prices.loc[next_date].mean() - prices.loc[current_date].mean()) / prices.loc[current_date].mean()
    
    portfolio_returns.append(portfolio_return)
    benchmark_returns.append(benchmark_return)
    dates_used.append(current_date)

print(f"Backtest complete: {len(dates_used)} months simulated")
# Performance metrics
portfolio_returns = pd.Series(portfolio_returns, index=dates_used)
benchmark_returns = pd.Series(benchmark_returns, index=dates_used)

# Cumulative returns
cumulative_portfolio = (1 + portfolio_returns).cumprod()
cumulative_benchmark = (1 + benchmark_returns).cumprod()

# Key metrics
total_return_portfolio = cumulative_portfolio.iloc[-1] - 1
total_return_benchmark = cumulative_benchmark.iloc[-1] - 1
win_rate = (portfolio_returns > benchmark_returns).sum() / len(portfolio_returns)
avg_monthly_return = portfolio_returns.mean()
sharpe = portfolio_returns.mean() / portfolio_returns.std() * (12 ** 0.5)
max_drawdown = (cumulative_portfolio / cumulative_portfolio.cummax() - 1).min()

print("\n--- BACKTEST RESULTS ---")
print(f"Period: {dates_used[0].date()} to {dates_used[-1].date()}")
print(f"Months simulated: {len(dates_used)}")
print(f"\nStrategy total return:  {total_return_portfolio:.1%}")
print(f"Benchmark total return: {total_return_benchmark:.1%}")
print(f"\nWin rate vs benchmark: {win_rate:.1%}")
print(f"Average monthly return: {avg_monthly_return:.1%}")
print(f"Sharpe ratio: {sharpe:.2f}")
print(f"Max drawdown: {max_drawdown:.1%}")

# Plot
plt.figure(figsize=(12, 6))
plt.plot(cumulative_portfolio, label='Momentum Strategy', color='green')
plt.plot(cumulative_benchmark, label='Benchmark', color='blue')
plt.title('Momentum Strategy vs Benchmark — NiftyMidSmall400 Universe')
plt.xlabel('Date')
plt.ylabel('Cumulative Return')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('/Users/kalpeshshah/Desktop/backtest_results.png')
plt.show()
print("\nChart saved to Desktop as backtest_results.png")
from scipy import stats

# T-test — is our outperformance statistically significant?
excess_returns = portfolio_returns - benchmark_returns

t_stat, p_value = stats.ttest_1samp(excess_returns, 0)

print("\n--- STATISTICAL SIGNIFICANCE ---")
print(f"Mean excess return per month: {excess_returns.mean():.2%}")
print(f"T-statistic: {t_stat:.2f}")
print(f"P-value: {p_value:.4f}")

if p_value < 0.05:
    print("Result: Statistically significant at 95% confidence level")
else:
    print("Result: Not statistically significant at 95% confidence level")