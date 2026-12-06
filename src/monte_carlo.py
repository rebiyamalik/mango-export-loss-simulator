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
    # Independent component streams prevent policy-specific jump draws from shifting\n    # the random scenarios used by delay, temperature, quality and price models.\n    streams = np.random.SeedSequence(config.seed).spawn(5)\n    jump_rng, delay_rng, temperature_rng, deterioration_rng, price_rng = (\n        np.random.default_rng(stream) for stream in streams\n    )\n    n = config.simulations\n    # Poisson intensity: expected event count per shipment, not a Bernoulli probability.\n    event_rate = config.jump_event_rate*p["jump_event_rate_multiplier"]\n    _, jump_days, jump_cost = sample_disruption_jumps(jump_rng, n, event_rate, config.jump_mean_extra_days, config.jump_mean_cost_pkr)\n    # Sample the same baseline delay scenarios for every policy, then apply the\n    # policy's fixed day reduction to each shipment (floored at zero).\n    baseline_delay = sample_delay_days(delay_rng, n, config.delay_mean_days, config.delay_std_days)\n    delay = np.maximum(0.0, baseline_delay - p["delay_reduction_days"])\n    transit = config.base_transit_days + delay + jump_days\n    temp_noise = temperature_rng.normal(0, 2.0, n)\n    temperature = np.maximum(-5, config.ambient_temperature_c + temp_noise)\n    unsaleable, downgraded, spoilage_probability = sample_deterioration(deterioration_rng, transit, temperature, config.variety, p["temperature_reduction_c"])\n    price = simulate_market_price(price_rng, config.initial_price_pkr_per_kg, transit, n, config.annual_price_drift, config.annual_price_volatility)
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
        "saleable_kg": saleable_qty, "transit_days": transit, "transport_delay_days": delay, "market_price": price,
        "metrics": calculate_risk_metrics(losses),
        "policy_cost_pkr": p["policy_cost_pkr"],
    }
