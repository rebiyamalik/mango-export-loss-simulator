"""Compound Poisson jump events for rare disruption shocks."""
import numpy as np

def sample_disruption_jumps(rng, n, event_probability=0.04, mean_extra_days=3.0, mean_cost_pkr=15000.0):
    if n < 1 or not 0 <= event_probability <= 1 or mean_extra_days < 0 or mean_cost_pkr < 0:
        raise ValueError("Invalid jump-process parameters.")
    events = rng.poisson(event_probability, n)
    extra_days = rng.gamma(shape=np.maximum(events, 1), scale=mean_extra_days) * (events > 0)
    extra_cost = rng.gamma(shape=np.maximum(events, 1), scale=mean_cost_pkr) * (events > 0)
    return events, extra_days, extra_cost
