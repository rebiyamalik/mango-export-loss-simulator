"""Positive, right-skewed transit-delay model.

Gamma distribution parameters are matched to the requested arithmetic mean and
standard deviation. All defaults remain illustrative until fitted to route data.
"""
import numpy as np


def sample_delay_days(rng, n, mean_days=2.0, std_days=1.5, policy_reduction_days=0.0):
    params = np.asarray([mean_days, std_days, policy_reduction_days], dtype=float)
    if (
        not isinstance(n, (int, np.integer))
        or isinstance(n, (bool, np.bool_))
        or n < 1
        or not np.all(np.isfinite(params))
        or mean_days < 0
        or std_days < 0
        or policy_reduction_days < 0
    ):
        raise ValueError("Invalid delay-model parameters.")

    adjusted_mean = max(0.0, mean_days - policy_reduction_days)
    if adjusted_mean == 0 or std_days == 0:
        return np.full(int(n), adjusted_mean, dtype=float)

    shape = (adjusted_mean / std_days) ** 2
    scale = (std_days ** 2) / adjusted_mean
    return rng.gamma(shape=shape, scale=scale, size=int(n))
