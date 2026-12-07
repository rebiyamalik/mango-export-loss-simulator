"""Monte Carlo shipment-risk simulator. Defaults are illustrative and require calibration."""
from dataclasses import dataclass
import numpy as np
from stochastic_delay import sample_delay_days
from deterioration_model import sample_deterioration
from price_diffusion import simulate_market_price
from disruption_jumps import sample_disruption_jumps
from risk_metrics import calculate_risk_metrics

@dataclass
class SimulationConfig:
    quantity_kg: float = 10000.0
    initial_price_pkr_per_kg: float = 250.0
    variety: str = "Sindhri"
    base_transit_days: float = 8.0
    delay_mean_days: float = 2.0
    delay_std_days: float = 1.5
    ambient_temperature_c: float = 28.0
    annual_price_drift: float = 0.0
    annual_price_volatility: float = 0.25
    jump_event_rate: float = 0.04
    jump_mean_extra_days: float = 3.0
    jump_mean_cost_pkr: float = 15000.0
    salvage_price_pkr_per_kg: float = 20.0
    downgrade_discount_fraction: float = 0.35
    additional_cost_pkr: float = 0.0
    seed: int = 42
    simulations: int = 10000

POLICIES = {
    "Baseline": {"delay_reduction_days": 0.0, "temperature_reduction_c": 0.0, "jump_event_rate_multiplier": 1.0, "policy_cost_pkr": 0.0},
    "Faster transport": {"delay_reduction_days": 1.5, "temperature_reduction_c": 0.0, "jump_event_rate_multiplier": 0.85, "policy_cost_pkr": 12000.0},
    "Improved cold chain": {"delay_reduction_days": 0.0, "temperature_reduction_c": 6.0, "jump_event_rate_multiplier": 1.0, "policy_cost_pkr": 18000.0},
    "Backup logistics": {"delay_reduction_days": 1.0, "temperature_reduction_c": 2.0, "jump_event_rate_multiplier": 0.55, "policy_cost_pkr": 22000.0},
    "Combined strategy": {"delay_reduction_days": 1.5, "temperature_reduction_c": 6.0, "jump_event_rate_multiplier": 0.5, "policy_cost_pkr": 35000.0},
}


def _sample_policy_disruption_jumps(rng, n, base_event_rate, rate_multiplier, mean_extra_days, mean_cost_pkr):
    """Couple policy disruption shocks using shared Poisson events and thinning.

    Starting from Poisson(base_event_rate) candidate events and retaining each
    with probability rate_multiplier yields Poisson(base_event_rate * multiplier).
    Event severities are shared across policies, making comparisons paired.
    """
    values = np.asarray([base_event_rate, rate_multiplier, mean_extra_days, mean_cost_pkr], dtype=float)
    if not np.all(np.isfinite(values)) or np.any(values < 0) or rate_multiplier > 1:
        raise ValueError("Invalid disruption rate, policy multiplier, or event severity.")
    candidate_counts = rng.poisson(base_event_rate, n)
    max_events = int(candidate_counts.max()) if n else 0
    if max_events == 0:
        zeros = np.zeros(n, dtype=float)
        return zeros, zeros.copy(), np.zeros(n, dtype=int)

    event_uniforms = rng.random((n, max_events))
    event_days = rng.exponential(mean_extra_days, (n, max_events)) if mean_extra_days else np.zeros((n, max_events))
    event_costs = rng.exponential(mean_cost_pkr, (n, max_events)) if mean_cost_pkr else np.zeros((n, max_events))
    candidate_mask = np.arange(max_events)[None, :] < candidate_counts[:, None]
    retained = candidate_mask & (event_uniforms < rate_multiplier)
    return (
        np.sum(np.where(retained, event_days, 0.0), axis=1),
        np.sum(np.where(retained, event_costs, 0.0), axis=1),
        retained.sum(axis=1),
    )

def simulate_policy(config, policy_name="Baseline"):
    if policy_name not in POLICIES:
        raise ValueError("Unknown operating policy.")
    core_values = np.asarray([config.quantity_kg, config.initial_price_pkr_per_kg, config.base_transit_days], dtype=float)
    if not np.all(np.isfinite(core_values)) or config.quantity_kg <= 0 or config.initial_price_pkr_per_kg < 0 or config.base_transit_days < 0:
        raise ValueError("Quantity, price and transit time must be finite; quantity must be positive and price/duration non-negative.")
    if not isinstance(config.simulations, (int, np.integer)) or isinstance(config.simulations, (bool, np.bool_)) or config.simulations < 100 or config.simulations > 500000:
        raise ValueError("Use an integer between 100 and 500,000 simulations.")
    nonnegative = (
        config.initial_price_pkr_per_kg, config.delay_mean_days, config.delay_std_days,
        config.ambient_temperature_c, config.annual_price_volatility,
        config.jump_event_rate, config.jump_mean_extra_days, config.jump_mean_cost_pkr,
        config.salvage_price_pkr_per_kg, config.additional_cost_pkr,
    )
    if not np.all(np.isfinite(nonnegative)) or not np.isfinite(config.annual_price_drift) or any(value < 0 for value in nonnegative):
        raise ValueError("Model parameters must be finite; prices, delays, volatility, rates and costs must be non-negative.")
    if not 0 <= config.downgrade_discount_fraction <= 1:
        raise ValueError("Downgrade discount fraction must be between 0 and 1.")
    if config.annual_price_drift <= -1:
        raise ValueError("Annual price drift must be greater than -1.")
    if not isinstance(config.seed, (int, np.integer)) or isinstance(config.seed, (bool, np.bool_)) or config.seed < 0:
        raise ValueError("Seed must be a non-negative integer.")
    if not 0 <= config.jump_event_rate <= 10:
        raise ValueError("Expected disruption events per shipment must be between 0 and 10.")
    p = POLICIES[policy_name]
    # Independent component streams keep each random process aligned across policies.
    streams = np.random.SeedSequence(config.seed).spawn(5)
    jump_rng, delay_rng, temperature_rng, deterioration_rng, price_rng = (
        np.random.default_rng(stream) for stream in streams
    )
    n = config.simulations

    # Generate common underlying disruption opportunities and thin them by
    # each policy's Poisson-rate multiplier. This couples policy scenarios.
    jump_days, jump_cost, disruption_events = _sample_policy_disruption_jumps(
        jump_rng,
        n,
        config.jump_event_rate,
        p["jump_event_rate_multiplier"],
        config.jump_mean_extra_days,
        config.jump_mean_cost_pkr,
    )

    # Sample the same baseline delays for every policy, then subtract a fixed
    # number of days from each shipment, with a floor at zero.
    baseline_delay = sample_delay_days(delay_rng, n, config.delay_mean_days, config.delay_std_days)
    delay = np.maximum(0.0, baseline_delay - p["delay_reduction_days"])
    transit = config.base_transit_days + delay + jump_days
    temp_noise = temperature_rng.normal(0, 2.0, n)
    temperature = np.maximum(-5, config.ambient_temperature_c + temp_noise)
    unsaleable, downgraded, spoilage_probability = sample_deterioration(
        deterioration_rng, transit, temperature, config.variety, p["temperature_reduction_c"]
    )
    price = simulate_market_price(price_rng, config.initial_price_pkr_per_kg, transit, n, config.annual_price_drift, config.annual_price_volatility)
    unsaleable_qty = config.quantity_kg*unsaleable
    downgraded_qty = config.quantity_kg*downgraded
    saleable_qty = np.maximum(0, config.quantity_kg-unsaleable_qty-downgraded_qty)
    lost_value = unsaleable_qty*price
    downgrade_loss = downgraded_qty*price*config.downgrade_discount_fraction
    salvage = unsaleable_qty*np.minimum(config.salvage_price_pkr_per_kg, price)
    operating_cost = config.additional_cost_pkr + jump_cost + p["policy_cost_pkr"]
    losses = np.maximum(0, lost_value + downgrade_loss - salvage + operating_cost)
    return {
        "losses": losses, "unsaleable_kg": unsaleable_qty, "downgraded_kg": downgraded_qty, "spoilage_probability": spoilage_probability,
        "saleable_kg": saleable_qty, "transit_days": transit, "transport_delay_days": delay, "disruption_event_count": disruption_events, "market_price": price,
        "metrics": calculate_risk_metrics(losses),
        "policy_cost_pkr": p["policy_cost_pkr"],
    }
