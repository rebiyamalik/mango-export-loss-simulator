"""Geometric Brownian motion market-price diffusion."""
import numpy as np

def simulate_market_price(rng, initial_price, horizon_days, n=None, annual_drift=0.0, annual_volatility=0.25):
    """Simulate price at each path's own horizon (scalar or vector, in days)."""
    if initial_price < 0 or annual_volatility < 0:
        raise ValueError("Invalid price-model parameters.")
    horizons = np.asarray(horizon_days, dtype=float)
    if np.any(horizons < 0):
        raise ValueError("Price horizon cannot be negative.")
    if horizons.ndim == 0:
        if n is None or n < 1:
            raise ValueError("n must be positive for a scalar horizon.")
        horizons = np.full(n, float(horizons))
    dt = horizons / 365.0
    z = rng.normal(0.0, 1.0, horizons.size)
    return initial_price * np.exp((annual_drift-0.5*annual_volatility**2)*dt + annual_volatility*np.sqrt(dt)*z)
