"""Temperature/time quality hazard aggregated across route stages.

Fruit sensitivity coefficients are illustrative scenario multipliers, not validated
shelf-life kinetics or measured spoilage rates for commercial export shipments.
"""
import numpy as np

VARIETY_SENSITIVITY = {
    "Sindhri": 1.0,
    "White Chaunsa": 1.08,
    "Anwar Ratol": 1.12,
    "Mango": 1.05,
    "Kinnow / Citrus": 0.72,
    "Dates": 0.28,
    "Banana": 1.18,
    "Guava": 1.12,
    "Apple": 0.48,
    "Grapes": 1.10,
    "Apricot": 1.22,
    "Peach": 1.25,
    "Pomegranate": 0.58,
    "Lychee": 1.20,
    "Plum": 1.08,
    "Cherry": 1.15,
    "Muskmelon": 0.85,
    "Watermelon": 0.72,
    "Fig": 0.82,
    "Strawberry": 1.30,
    "Persimmon": 0.78,
    "Loquat": 1.12,
    "Ber (Indian Jujube)": 0.75,
}


def sample_deterioration(rng, transit_days, temperature_c, variety, policy_temperature_reduction_c=0.0):
    if variety not in VARIETY_SENSITIVITY:
        raise ValueError(f"Unsupported variety: {variety}")
    durations = np.asarray(transit_days, dtype=float)
    temperatures = np.asarray(temperature_c, dtype=float)
    if durations.ndim == 1:
        durations = durations[:, None]
    if temperatures.ndim == 1:
        temperatures = temperatures[:, None]
    if durations.ndim != 2 or temperatures.ndim != 2 or durations.shape != temperatures.shape:
        raise ValueError("Transit durations and temperatures must have matching shipment-by-stage shapes.")
    if not np.all(np.isfinite(durations)) or not np.all(np.isfinite(temperatures)) or np.any(durations < 0):
        raise ValueError("Transit durations and temperatures must be finite; durations cannot be negative.")
    if not np.isfinite(policy_temperature_reduction_c) or policy_temperature_reduction_c < 0:
        raise ValueError("Policy temperature reduction must be finite and non-negative.")

    effective_temp = np.maximum(0.0, temperatures - policy_temperature_reduction_c)
    thermal_exposure = np.maximum(0.0, effective_temp - 10.0)
    stage_severity = VARIETY_SENSITIVITY[variety] * (
        0.012 * durations + 0.0018 * thermal_exposure * durations
    )
    cumulative_severity = stage_severity.sum(axis=1)
    event_probability = np.clip(1.0 - np.exp(-cumulative_severity), 0.0, 0.95)
    event = rng.random(durations.shape[0]) < event_probability
    unsaleable_share = rng.beta(2.0, 8.0, durations.shape[0]) * event
    downgrade_share = np.clip(
        rng.beta(2.0, 5.0, durations.shape[0]) * event,
        0.0, 0.95 - unsaleable_share,
    )
    return unsaleable_share, downgrade_share, event_probability
