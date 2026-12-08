"""Multi-stage Monte Carlo shipment-risk simulator.

Route stages represent farm-to-port transport, port handling and international transit. Default durations are illustrative and must be calibrated from route-level shipment records.
"""
from dataclasses import dataclass
import numpy as np
from stochastic_delay import sample_delay_days
from deterioration_model import sample_deterioration
from price_diffusion import simulate_market_price
from risk_metrics import calculate_risk_metrics

# Shares allocate the configured total stochastic delay mean and variance.
STAGE_NAMES = ("Inland: farm to export port", "Export port handling", "International transit")
STAGE_DELAY_SHARES = np.asarray([0.50, 0.30, 0.20], dtype=float)
STAGE_BASE_DEFAULTS = (2.0, 1.5, 4.5)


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
    inland_base_days: float = 2.0
    port_base_days: float = 1.5
    sea_base_days: float = 4.5
    sea_temperature_c: float = 8.0


POLICIES = {
    "Baseline": {"delay_reduction_days": 0.0, "temperature_reduction_c": 0.0, "jump_event_rate_multiplier": 1.0, "policy_cost_pkr": 0.0},
    "Faster transport": {"delay_reduction_days": 1.5, "temperature_reduction_c": 0.0, "jump_event_rate_multiplier": 0.85, "policy_cost_pkr": 12000.0},
    "Improved cold chain": {"delay_reduction_days": 0.0, "temperature_reduction_c": 6.0, "jump_event_rate_multiplier": 1.0, "policy_cost_pkr": 18000.0},
    "Backup logistics": {"delay_reduction_days": 1.0, "temperature_reduction_c": 2.0, "jump_event_rate_multiplier": 0.55, "policy_cost_pkr": 22000.0},
    "Combined strategy": {"delay_reduction_days": 1.5, "temperature_reduction_c": 6.0, "jump_event_rate_multiplier": 0.5, "policy_cost_pkr": 35000.0},
}


def _sample_policy_disruption_jumps(rng, n, base_event_rate, rate_multiplier, mean_extra_days, mean_cost_pkr):
    """Couple policy disruption shocks using shared Poisson events and thinning."""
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


def _allocate_delay_reduction(stage_delays, reduction_days):
    """Apply faster-transport savings in route order, never creating negative delay."""
    remaining = float(reduction_days)
    adjusted = stage_delays.copy()
    for stage_index in range(adjusted.shape[1]):
        reduction = np.minimum(adjusted[:, stage_index], remaining)
        adjusted[:, stage_index] -= reduction
        remaining = np.maximum(0.0, remaining - reduction)
    return adjusted


def simulate_policy(config, policy_name="Baseline"):
    if policy_name not in POLICIES:
        raise ValueError("Unknown operating policy.")
    core_values = np.asarray([
        config.quantity_kg, config.initial_price_pkr_per_kg, config.base_transit_days,
        config.inland_base_days, config.port_base_days, config.sea_base_days,
        config.sea_temperature_c,
    ], dtype=float)
    if not np.all(np.isfinite(core_values)) or config.quantity_kg <= 0 or np.any(core_values[1:] < 0):
        raise ValueError("Quantity, price, stage durations and sea temperature must be finite; quantity must be positive and other values non-negative.")
    if not np.isclose(config.inland_base_days + config.port_base_days + config.sea_base_days, config.base_transit_days, atol=1e-6):
        raise ValueError("Base transit time must equal inland + port + sea stage durations.")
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
    streams = np.random.SeedSequence(config.seed).spawn(7)
    jump_rng, delay_rng, temperature_rng, deterioration_rng, price_rng, inland_rng, port_rng = (
        np.random.default_rng(stream) for stream in streams
    )
    n = config.simulations

    jump_days, jump_cost, disruption_events = _sample_policy_disruption_jumps(
        jump_rng, n, config.jump_event_rate, p["jump_event_rate_multiplier"],
        config.jump_mean_extra_days, config.jump_mean_cost_pkr,
    )

    # Split the configured aggregate delay into independent stage-level Gamma
    # delays. Means sum to the aggregate mean; variances sum to its variance.
    stage_rngs = (inland_rng, port_rng, delay_rng)
    stage_delay_columns = []
    for stage_rng, share in zip(stage_rngs, STAGE_DELAY_SHARES):
        stage_delay_columns.append(sample_delay_days(
            stage_rng, n, config.delay_mean_days * share,
            config.delay_std_days * np.sqrt(share),
        ))
    baseline_stage_delays = np.column_stack(stage_delay_columns)
    stage_delays = _allocate_delay_reduction(baseline_stage_delays, p["delay_reduction_days"])

    base_stage_days = np.asarray(
        [config.inland_base_days, config.port_base_days, config.sea_base_days], dtype=float
    )
    # Allocate route-wide disruption time proportionally across stages; this
    # avoids falsely assigning every disruption to the port or sea leg.
    disruption_shares = (
        base_stage_days / config.base_transit_days
        if config.base_transit_days > 0
        else np.asarray([0.25, 0.1875, 0.5625], dtype=float)
    )
    disruption_stage_days = jump_days[:, None] * disruption_shares[None, :]
    stage_days = base_stage_days[None, :] + stage_delays + disruption_stage_days
    transit = stage_days.sum(axis=1)

    # Ambient exposure applies to inland and port stages; sea exposure uses a
    # separate reefer-air assumption. Neither is a measured pulp temperature.
    inland_temp = np.maximum(-5.0, config.ambient_temperature_c + temperature_rng.normal(0, 2.0, n))
    port_temp = np.maximum(-5.0, config.ambient_temperature_c + temperature_rng.normal(0, 2.0, n))
    sea_temp = np.maximum(-5.0, config.sea_temperature_c + temperature_rng.normal(0, 1.0, n))
    stage_temperatures = np.column_stack([inland_temp, port_temp, sea_temp])

    unsaleable, downgraded, spoilage_probability = sample_deterioration(
        deterioration_rng, stage_days, stage_temperatures, config.variety,
        p["temperature_reduction_c"],
    )
    price = simulate_market_price(
        price_rng, config.initial_price_pkr_per_kg, transit, n,
        config.annual_price_drift, config.annual_price_volatility,
    )
    unsaleable_qty = config.quantity_kg * unsaleable
    downgraded_qty = config.quantity_kg * downgraded
    saleable_qty = np.maximum(0, config.quantity_kg - unsaleable_qty - downgraded_qty)
    lost_value = unsaleable_qty * price
    downgrade_loss = downgraded_qty * price * config.downgrade_discount_fraction
    salvage = unsaleable_qty * np.minimum(config.salvage_price_pkr_per_kg, price)
    operating_cost = config.additional_cost_pkr + jump_cost + p["policy_cost_pkr"]
    losses = np.maximum(0, lost_value + downgrade_loss - salvage + operating_cost)
    return {
        "losses": losses, "unsaleable_kg": unsaleable_qty, "downgraded_kg": downgraded_qty,
        "spoilage_probability": spoilage_probability, "saleable_kg": saleable_qty,
        "transit_days": transit, "transport_delay_days": stage_delays.sum(axis=1),
        "disruption_event_count": disruption_events, "disruption_cost_pkr": jump_cost, "market_price": price,
        "stage_names": STAGE_NAMES, "stage_days": stage_days,
        "stage_delay_days": stage_delays, "stage_temperature_c": stage_temperatures,
        "metrics": calculate_risk_metrics(losses),
        "packing_logistics_cost_pkr": float(config.additional_cost_pkr),
        "policy_cost_pkr": p["policy_cost_pkr"],
    }
