import pandas as pd
import numpy as np
import yfinance as yf

# Load the universe
df = pd.read_csv('/Users/kalpeshshah/Downloads/ind_niftymidsmallcap400list.csv')
df['Ticker'] = df['Symbol'] + '.NS'
tickers = df['Ticker'].tolist()

print(f"Universe loaded: {len(tickers)} stocks")
print(tickers[:5])
# Market trend filter
nifty = yf.download('^CRSLDX', period='1y', auto_adjust=True)
nifty_close = nifty['Close']
nifty_200ma = nifty_close.rolling(200).mean()

latest_close = nifty_close.iloc[-1].item()
latest_200ma = nifty_200ma.iloc[-1].item()

if latest_close > latest_200ma:
    market_trend = 'UP'
else:
    market_trend = 'DOWN'

print(f"Nifty latest close: {latest_close:.2f}")
print(f"Nifty 200 DMA: {latest_200ma:.2f}")
print(f"Market trend: {market_trend}")
# Relative strength filter
print("\nDownloading price data for all stocks... this will take a few minutes")

raw = yf.download(tickers, period='1y', auto_adjust=True)
prices = raw['Close']

# Calculate benchmark return from our own universe
benchmark_6m = prices.iloc[-1].mean() / prices.iloc[-126].mean() - 1

# Calculate 6 month returns for each stock
returns_6m = prices.iloc[-1] / prices.iloc[-126] - 1

# Relative strength = stock return minus benchmark return
rs = returns_6m - benchmark_6m

# Keep only stocks with positive relative strength
rs_positive = rs[rs > 0].sort_values(ascending=False)

print(f"\nUniverse 6 month return: {benchmark_6m:.1%}")
print(f"Stocks outperforming benchmark: {len(rs_positive)} out of {len(tickers)}")
print(f"Stocks passing relative strength filter: {len(rs_positive)}")
# 52 week high filter
high_52w = prices.iloc[-252:].max()
current_price = prices.iloc[-1]

# Stocks within 10% of their 52 week high
pct_from_high = (current_price - high_52w) / high_52w

# Filter to stocks in rs_positive list only
pct_from_high = pct_from_high[rs_positive.index]
near_high = pct_from_high[pct_from_high >= -0.10]

print(f"\nStocks near 52 week high (within 10%): {len(near_high)}")
print(near_high.sort_values(ascending=False))
# Volume filter
volume = raw['Volume']

# Average volume over last 5 days vs 50 day average
avg_volume_50d = volume.iloc[-50:].mean()
avg_volume_5d = volume.iloc[-5:].mean()

# Volume ratio for stocks that passed previous filters
volume_ratio = avg_volume_5d / avg_volume_50d
volume_ratio_filtered = volume_ratio[near_high.index]
high_volume = volume_ratio_filtered[volume_ratio_filtered >= 1.2]

print(f"\nStocks with strong volume confirmation: {len(high_volume)}")
print(high_volume.sort_values(ascending=False))
# Final output — combined scorecard
final = pd.DataFrame({
    'Relative_Strength': rs_positive[high_volume.index],
    'Pct_From_52w_High': pct_from_high[high_volume.index],
    'Volume_Ratio': high_volume
}).sort_values('Relative_Strength', ascending=False)

final['Pct_From_52w_High'] = (final['Pct_From_52w_High'] * 100).round(2).astype(str) + '%'
final['Relative_Strength'] = (final['Relative_Strength'] * 100).round(2).astype(str) + '%'
final['Volume_Ratio'] = final['Volume_Ratio'].round(2).astype(str) + 'x'

print("\n--- FINAL MOMENTUM SHORTLIST ---")
print(f"Market Trend: {market_trend}")
print(f"Stocks screened: 400 | RS filter: {len(rs_positive)} | Near highs: {len(near_high)} | Final: {len(final)}")
print("\n")
print(final.to_string())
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