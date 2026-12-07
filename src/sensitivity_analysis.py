"""One-at-a-time sensitivity analysis for the Monte Carlo baseline policy."""
from dataclasses import replace

import pandas as pd

from monte_carlo import SimulationConfig, simulate_policy


def sensitivity_parameter_ranges(config):
    """Return transparent low/high scenarios around current input assumptions."""
    return [
        ("Mean additional route delay (days)", "delay_mean_days",
         max(0.0, config.delay_mean_days - 1.0), config.delay_mean_days + 1.0),
        ("Inland/port ambient exposure temperature (°C)", "ambient_temperature_c",
         max(0.0, config.ambient_temperature_c - 5.0), config.ambient_temperature_c + 5.0),
        ("Sea-leg reefer-air assumption (°C)", "sea_temperature_c",
         max(0.0, config.sea_temperature_c - 3.0), config.sea_temperature_c + 3.0),
        ("Annual price volatility", "annual_price_volatility",
         max(0.0, config.annual_price_volatility - 0.10),
         min(1.0, config.annual_price_volatility + 0.10)),
        ("Expected disruption events / shipment", "jump_event_rate",
         max(0.0, config.jump_event_rate * 0.5),
         min(10.0, config.jump_event_rate * 1.5)),
        ("Initial market price (PKR/kg)", "initial_price_pkr_per_kg",
         config.initial_price_pkr_per_kg * 0.8,
         config.initial_price_pkr_per_kg * 1.2),
        ("Base route transit time (days)", "base_transit_days",
         max(0.0, config.base_transit_days - 2.0),
         config.base_transit_days + 2.0),
    ]


def _scenario_config(config, field, value):
    """Keep the three route stages reconciled when changing total route time."""
    if field != "base_transit_days":
        return replace(config, **{field: value})
    current = config.base_transit_days
    if current == 0:
        # With no base duration, allocate a changed total using the documented
        # illustrative stage shares rather than creating an invalid route.
        shares = (0.25, 0.1875, 0.5625)
    else:
        shares = (
            config.inland_base_days / current,
            config.port_base_days / current,
            config.sea_base_days / current,
        )
    return replace(
        config,
        base_transit_days=value,
        inland_base_days=value * shares[0],
        port_base_days=value * shares[1],
        sea_base_days=value * shares[2],
    )


def run_sensitivity_analysis(config):
    """Re-run Baseline at low/high input values, holding other inputs fixed.

    Reuses the seed to reduce Monte Carlo noise. Route-time scenarios scale
    the stage durations proportionally to preserve their configured total.
    This is scenario analysis, not a confidence interval or empirical fit.
    """
    base_result = simulate_policy(config, "Baseline")
    base_loss = base_result["metrics"]["expected_loss_pkr"]
    rows = []

    for label, field, low_value, high_value in sensitivity_parameter_ranges(config):
        low_config = _scenario_config(config, field, low_value)
        high_config = _scenario_config(config, field, high_value)
        low_loss = simulate_policy(low_config, "Baseline")["metrics"]["expected_loss_pkr"]
        high_loss = simulate_policy(high_config, "Baseline")["metrics"]["expected_loss_pkr"]
        rows.append({
            "Parameter": label,
            "Low assumption": low_value,
            "Base assumption": getattr(config, field),
            "High assumption": high_value,
            "Expected loss - low (PKR)": low_loss,
            "Expected loss - base (PKR)": base_loss,
            "Expected loss - high (PKR)": high_loss,
            "Low change vs base (PKR)": low_loss - base_loss,
            "High change vs base (PKR)": high_loss - base_loss,
            "Maximum absolute change (PKR)": max(abs(low_loss - base_loss), abs(high_loss - base_loss)),
        })

    return pd.DataFrame(rows).sort_values(
        "Maximum absolute change (PKR)", ascending=True
    ).reset_index(drop=True)
