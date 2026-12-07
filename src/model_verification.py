"""Numerical verification checks for the stochastic engine.

These checks test mathematical/implementation behaviour under controlled
assumptions. They are not empirical validation against real mango shipments.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from deterioration_model import sample_deterioration
from monte_carlo import SimulationConfig, _sample_policy_disruption_jumps
from price_diffusion import simulate_market_price
from risk_metrics import calculate_risk_metrics
from stochastic_delay import sample_delay_days


def run_model_verification(config: SimulationConfig, n_checks: int = 100_000) -> pd.DataFrame:
    """Run reproducible numerical checks and return a compact results table."""
    if not isinstance(n_checks, int) or isinstance(n_checks, bool) or not 10_000 <= n_checks <= 500_000:
        raise ValueError("n_checks must be an integer between 10,000 and 500,000.")
    if config.delay_mean_days < 0 or config.delay_std_days < 0:
        raise ValueError("Delay mean and standard deviation must be non-negative.")
    if config.jump_event_rate < 0 or config.jump_event_rate > 10:
        raise ValueError("Expected disruption event rate must be between 0 and 10.")
    if config.initial_price_pkr_per_kg < 0 or config.annual_price_volatility < 0:
        raise ValueError("Price and volatility must be non-negative.")
    if config.annual_price_drift <= -1:
        raise ValueError("Annual price drift must be greater than -1.")

    seed_sequence = np.random.SeedSequence([int(config.seed), 91827])
    delay_seed, jump_seed, price_seed, deterioration_seed = seed_sequence.spawn(4)
    rows = []

    def add(name, observed, expected, tolerance, interpretation):
        passed = bool(np.isfinite(observed) and abs(observed - expected) <= tolerance)
        rows.append({
            "Verification check": name,
            "Observed": float(observed),
            "Expected": float(expected),
            "Tolerance": float(tolerance),
            "Status": "PASS" if passed else "CHECK",
            "What this checks": interpretation,
        })

    # Gamma delay sampler should reproduce the requested first two moments.
    delays = sample_delay_days(
        np.random.default_rng(delay_seed), n_checks,
        config.delay_mean_days, config.delay_std_days,
    )
    delay_mean_se = config.delay_std_days / np.sqrt(n_checks)
    add(
        "Transit-delay sample mean (days)", float(delays.mean()),
        float(config.delay_mean_days), max(0.002, 5 * delay_mean_se),
        "Gamma sampler reproduces the configured arithmetic mean.",
    )
    delay_std_se = config.delay_std_days / np.sqrt(2 * n_checks)
    add(
        "Transit-delay sample standard deviation (days)", float(delays.std()),
        float(config.delay_std_days), max(0.002, 5 * delay_std_se),
        "Gamma sampler reproduces the configured standard deviation.",
    )

    # Poisson event count should have the configured expected count.
    _, _, event_counts = _sample_policy_disruption_jumps(
        np.random.default_rng(jump_seed), n_checks,
        config.jump_event_rate, 1.0,
        config.jump_mean_extra_days, config.jump_mean_cost_pkr,
    )
    poisson_tolerance = max(0.003, 5 * np.sqrt(config.jump_event_rate / n_checks))
    add(
        "Disruption events per shipment", float(event_counts.mean()),
        float(config.jump_event_rate), poisson_tolerance,
        "Compound-Poisson event sampler reproduces its configured intensity.",
    )

    # Under GBM, E[S(t)] = S0 * exp(mu*t); compare to a Monte Carlo estimate.
    horizon_days = float(config.base_transit_days + config.delay_mean_days)
    horizon_years = horizon_days / 365.0
    prices = simulate_market_price(
        np.random.default_rng(price_seed),
        config.initial_price_pkr_per_kg,
        horizon_days,
        n_checks,
        config.annual_price_drift,
        config.annual_price_volatility,
    )
    expected_price = config.initial_price_pkr_per_kg * np.exp(config.annual_price_drift * horizon_years)
    theoretical_sd = expected_price * np.sqrt(
        np.expm1(config.annual_price_volatility ** 2 * horizon_years)
    )
    price_tolerance = max(0.01, 5 * theoretical_sd / np.sqrt(n_checks))
    add(
        "GBM mean market price (PKR/kg)", float(prices.mean()),
        float(expected_price), price_tolerance,
        "Geometric Brownian motion matches its theoretical arithmetic expectation.",
    )

    # Deterioration event probability should not fall when time or temperature rises.
    short = np.full(100, max(0.0, config.base_transit_days))
    long = short + 5.0
    cool = np.full(100, max(0.0, config.ambient_temperature_c - 5.0))
    hot = np.full(100, max(0.0, config.ambient_temperature_c + 5.0))
    _, _, p_short = sample_deterioration(
        np.random.default_rng(deterioration_seed), short, cool, config.variety
    )
    _, _, p_long = sample_deterioration(
        np.random.default_rng(deterioration_seed), long, cool, config.variety
    )
    _, _, p_hot = sample_deterioration(
        np.random.default_rng(deterioration_seed), short, hot, config.variety
    )
    time_monotonic = bool(np.all(p_long >= p_short))
    temp_monotonic = bool(np.all(p_hot >= p_short))
    rows.append({
        "Verification check": "Deterioration probability monotonicity",
        "Observed": float(time_monotonic and temp_monotonic),
        "Expected": 1.0,
        "Tolerance": 0.0,
        "Status": "PASS" if time_monotonic and temp_monotonic else "CHECK",
        "What this checks": "The configured hazard probability does not decrease when transit time or temperature increases.",
    })

    # Exact, hand-computable risk-metric fixture.
    known_losses = np.arange(1.0, 101.0)
    metrics = calculate_risk_metrics(known_losses, confidence=0.95)
    add(
        "Risk-metric expected loss", metrics["expected_loss_pkr"], 50.5, 1e-12,
        "Mean loss is calculated correctly on a known deterministic fixture.",
    )
    add(
        "Risk-metric 95% CVaR", metrics["cvar_pkr"], 98.0, 1e-12,
        "CVaR averages exactly the worst 5% of this 100-value fixture.",
    )

    return pd.DataFrame(rows)
