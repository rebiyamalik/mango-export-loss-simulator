"""Temperature/time-driven quality deterioration model with explicit variety assumptions."""
import numpy as np

VARIETY_SENSITIVITY = {"Sindhri": 1.0, "White Chaunsa": 1.08, "Anwar Ratol": 1.12}

def sample_deterioration(rng, transit_days, temperature_c, variety, policy_temperature_reduction_c=0.0):
    if variety not in VARIETY_SENSITIVITY:
        raise ValueError(f"Unsupported variety: {variety}")
    transit_days = np.asarray(transit_days, dtype=float)
    if np.any(transit_days < 0):
        raise ValueError("Transit days cannot be negative.")
    # Illustrative hazard coefficients; calibrate against shipment-level pulp-temperature and quality data.
    effective_temp = np.maximum(0.0, np.asarray(temperature_c, dtype=float)-policy_temperature_reduction_c)
    thermal_exposure = np.maximum(0.0, effective_temp-10.0)
    severity = VARIETY_SENSITIVITY[variety] * (0.012 * transit_days + 0.0018 * thermal_exposure * transit_days)
    event_probability = np.clip(1.0-np.exp(-severity), 0.0, 0.95)
    event = rng.random(transit_days.size) < event_probability
    # Conditional shares are illustrative and are not calibrated spoilage rates.
    unsaleable_share = rng.beta(2.0, 8.0, transit_days.size) * event
    downgrade_share = np.clip(rng.beta(2.0, 5.0, transit_days.size) * event, 0.0, 0.95-unsaleable_share)
    return unsaleable_share, downgrade_share, event_probability
