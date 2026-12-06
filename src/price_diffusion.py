"""Geometric Brownian motion market-price diffusion."""
import numpy as np

def simulate_market_price(rng, initial_price, horizon_days, n, annual_drift=0.0, annual_volatility=0.25):
    if initial_price < 0 or horizon_days < 0 or n < 1 or annual_volatility < 0:
        raise ValueError("Invalid price-model parameters.")
    dt = horizon_days / 365.0
    z = rng.normal(0.0, 1.0, n)
    return initial_price * np.exp((annual_drift-0.5*annual_volatility**2)*dt + annual_volatility*np.sqrt(dt)*z)
