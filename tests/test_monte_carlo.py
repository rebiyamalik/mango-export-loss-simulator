import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from monte_carlo import SimulationConfig, simulate_policy, _sample_policy_disruption_jumps
from risk_metrics import calculate_risk_metrics
from stochastic_delay import sample_delay_days

class MonteCarloTests(unittest.TestCase):
    def test_reproducible(self):
        c = SimulationConfig(simulations=1000, seed=7)
        self.assertTrue((simulate_policy(c)["losses"] == simulate_policy(c)["losses"]).all())

    def test_policies_produce_finite_nonnegative_losses(self):
        c = SimulationConfig(simulations=1000)
        for policy in ("Baseline", "Faster transport", "Improved cold chain", "Backup logistics", "Combined strategy"):
            r = simulate_policy(c, policy)
            self.assertTrue((r["losses"] >= 0).all())
            self.assertTrue(r["metrics"]["expected_loss_pkr"] >= 0)

    def test_invalid_config_rejected(self):
        for c in (SimulationConfig(quantity_kg=0), SimulationConfig(annual_price_volatility=-0.1),
                  SimulationConfig(jump_event_rate=11), SimulationConfig(delay_mean_days=-1),
                  SimulationConfig(simulations=100.5)):
            with self.assertRaises(ValueError):
                simulate_policy(c)

    def test_gamma_delay_matches_requested_mean_and_std(self):
        values = sample_delay_days(np.random.default_rng(5), 100000, 2.0, 1.0)
        self.assertLess(abs(values.mean() - 2.0), 0.02)
        self.assertLess(abs(values.std() - 1.0), 0.02)
        self.assertTrue((values >= 0).all())

    def test_zero_delay_is_deterministic(self):
        values = sample_delay_days(np.random.default_rng(5), 20, 0.0, 1.0)
        self.assertTrue((values == 0).all())

    def test_empirical_cvar_uses_exact_worst_tail_mass(self):
        metrics = calculate_risk_metrics([0, 0, 0, 0, 0, 0, 0, 0, 0, 100], 0.95)
        self.assertAlmostEqual(metrics["cvar_pkr"], 100.0)

    def test_non_finite_configuration_is_rejected(self):
        for config in (
            SimulationConfig(quantity_kg=float("nan")),
            SimulationConfig(delay_std_days=float("inf")),
            SimulationConfig(annual_price_drift=float("nan")),
        ):
            with self.assertRaises(ValueError):
                simulate_policy(config)

    def test_cvar_is_at_least_var(self):
        m = calculate_risk_metrics([1,2,3,4,5,6,7,8,9,10], .9)
        self.assertGreaterEqual(m["cvar_pkr"], m["var_pkr"])

    def test_policy_comparisons_share_baseline_delay_scenarios(self):
        config = SimulationConfig(simulations=2000, seed=19)
        baseline = simulate_policy(config, "Baseline")
        faster = simulate_policy(config, "Faster transport")
        combined = simulate_policy(config, "Combined strategy")
        expected_faster = np.maximum(0.0, baseline["transport_delay_days"] - 1.5)
        np.testing.assert_allclose(faster["transport_delay_days"], expected_faster)
        expected_combined = np.maximum(0.0, baseline["transport_delay_days"] - 1.5)
        np.testing.assert_allclose(combined["transport_delay_days"], expected_combined)

    def test_policy_disruption_events_are_paired_by_thinning(self):
        config = SimulationConfig(simulations=100000, seed=23, jump_event_rate=0.4)
        baseline = simulate_policy(config, "Baseline")
        faster = simulate_policy(config, "Faster transport")
        self.assertTrue(np.all(faster["disruption_event_count"] <= baseline["disruption_event_count"]))
        self.assertLess(abs(baseline["disruption_event_count"].mean() - 0.4), 0.015)
        self.assertLess(abs(faster["disruption_event_count"].mean() - 0.34), 0.015)

    def test_zero_disruption_rate_produces_no_events(self):
        config = SimulationConfig(simulations=1000, jump_event_rate=0.0)
        result = simulate_policy(config, "Combined strategy")
        self.assertTrue((result["disruption_event_count"] == 0).all())
        self.assertTrue((result["transit_days"] >= config.base_transit_days).all())

    def test_expected_event_intensity_not_capped_as_probability(self):
        c = SimulationConfig(simulations=2000, jump_event_rate=2.0, seed=13)
        r = simulate_policy(c)
        self.assertTrue((r["transit_days"] >= c.base_transit_days).all())

if __name__ == "__main__":
    unittest.main()
