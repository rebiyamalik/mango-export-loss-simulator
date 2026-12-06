"""Stochastic transit-delay model. Parameters are explicit assumptions, not fitted facts."""
import numpy as np

def sample_delay_days(rng, n, mean_days=2.0, std_days=1.5, policy_reduction_days=0.0):
    if n < 1 or mean_days < 0 or std_days < 0 or policy_reduction_days < 0:
        raise ValueError("Invalid delay-model parameters.")
    return np.maximum(0.0, rng.normal(max(0.0, mean_days-policy_reduction_days), std_days, n))
