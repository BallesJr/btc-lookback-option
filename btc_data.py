import yfinance as yf
import numpy as np
import matplotlib.pyplot as plt

# Inital configuration
ticker = 'BTC-USD'
btc_data = yf.download(ticker, period='1y', auto_adjust=True) # Import the data
btc_data.columns = [col[0] if isinstance(col, tuple) else col for col in btc_data.columns] # # Flatten multiindex columns from yfinance 

btc_data['daily_return'] = btc_data['Close'].pct_change().fillna(0) # Calculate daily percentage returns
btc_data['log_return'] = np.log(btc_data['Close'] / btc_data['Close'].shift(1)) # Calculate the daily increase or decrease

# Imagine the capital initial is $10 000
initial_capital = 10000
btc_data['equity_curve'] = initial_capital * (1 + btc_data['daily_return']).fillna(0).cumprod() # Calcualte the curve capital

btc_data['peak'] = btc_data['equity_curve'].cummax() # Find the high water mark
btc_data['drawdown'] = (btc_data['equity_curve'] - btc_data['peak']) / btc_data['peak'] # Find the drawdown from the peaks

annual_volatility = btc_data['log_return'].std() * np.sqrt(365) # Calculate annualized volatility (standard for options pricing)

# Consider a discrete lookback option (daily fixed)
# Parameters
S0 = btc_data['Close'].iloc[-1] # Spot price currently
T = 1.0 # Time to maturity (1y)
r = 0.04 # Risk-free rate
sigma = annual_volatility # Volatility
steps = 365 # Daily frequency (365 days/year)
simulations = 10000 # Number of the random paths

# Monte Carlo simulation
dt = T/steps
z = np.random.standard_normal((steps, simulations)) # Generate random shocks
path_returns = np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z) # Generate a random brownian movement

price_paths = S0 * path_returns.cumprod(axis=0) # Create the price's paths

min_prices = np.min(price_paths, axis=0) # Calculate the minimum price
payoffs = np.maximum(price_paths[-1] - min_prices, 0) # Profit: final price - lowest point reached

lookback_price = np.exp(-r * T) * np.mean(payoffs) # Value of the lookback option

# Print the results
print(f"---{ticker}---")
print(f"Final value: ${btc_data['equity_curve'].iloc[-1]:.2f}")
print(f"Max drawdown: {btc_data['drawdown'].min() * 100:.2f}%")
print(f"Annual volatility: {annual_volatility * 100:.2f}%")
print(f"Lookback option price: ${lookback_price:.2f}")

# Visualize
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 12))

# Visualize the value of your portfolio (equity curve)
ax1.plot(btc_data['equity_curve'], label='Portfolio Value', color='orange')
ax1.set_title(f"BTC strategy equity curve")
ax1.set_ylabel("USD ($)")
ax1.grid(True, alpha=0.3)
ax1.legend()

# Visualize the drawdown
ax2.fill_between(btc_data.index, btc_data['drawdown'] * 100, 0, color='red', alpha=0.3, label='Drawdown')
ax2.set_title("Historical drawdown")
ax2.set_ylabel("Drawdown %")
ax2.grid(True, alpha=0.3)
ax2.legend()

# Visualize the future (Monte Carlo paths)
ax3.plot(price_paths[:, :20]) # Draw the first 20 paths (to no saturate)
ax3.set_title(f"20 simulated paths for {ticker} (Next 365 days)")
ax3.set_xlabel("Days from today")
ax3.set_ylabel("Price (USD)")
ax3.grid(True, alpha=0.3)
ax3.axhline(S0, color='black', linestyle='--', label='Starting Price (Spot)')
ax3.legend()

plt.tight_layout()
plt.subplots_adjust(hspace = 0.4)
plt.show()

