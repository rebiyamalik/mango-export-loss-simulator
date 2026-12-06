"""Compound Poisson jump events for disruption shocks.

event_rate is the expected number of disruption events per shipment (Poisson
intensity), not a Bernoulli probability; values greater than one are valid.
"""
import numpy as np


def sample_disruption_jumps(
    rng,
    n,
    event_rate=0.04,
    mean_extra_days=3.0,
    mean_cost_pkr=15000.0,
):
    if (
        not isinstance(n, (int, np.integer))
        or n < 1
        or not np.isfinite(event_rate)
        or event_rate < 0
        or not np.isfinite(mean_extra_days)
        or mean_extra_days < 0
        or not np.isfinite(mean_cost_pkr)
        or mean_cost_pkr < 0
    ):
        raise ValueError("Invalid Poisson intensity, sample size, or jump severity.")

    events = rng.poisson(event_rate, n)
    extra_days = np.zeros(n, dtype=float)
    extra_cost = np.zeros(n, dtype=float)
    affected = events > 0
    if np.any(affected):
        extra_days[affected] = rng.gamma(
            shape=events[affected], scale=mean_extra_days
        )
        extra_cost[affected] = rng.gamma(
            shape=events[affected], scale=mean_cost_pkr
        )
    return events, extra_days, extra_cost
