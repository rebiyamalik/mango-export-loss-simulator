import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from monte_carlo import SimulationConfig, simulate_policy
from sensitivity_analysis import run_sensitivity_analysis, sensitivity_parameter_ranges, _scenario_config


class SensitivityAnalysisTests(unittest.TestCase):
    def test_sensitivity_returns_seven_parameters_and_expected_columns(self):
        config = SimulationConfig(simulations=500, seed=31)
        result = run_sensitivity_analysis(config)
        self.assertEqual(len(result), 7)
        self.assertIn("Parameter", result.columns)
        self.assertIn("Expected loss - base (PKR)", result.columns)
        self.assertIn("Maximum absolute change (PKR)", result.columns)
        self.assertTrue(np.isfinite(result.select_dtypes(include=[np.number]).to_numpy()).all())

    def test_base_loss_matches_monte_carlo_baseline(self):
        config = SimulationConfig(simulations=500, seed=32)
        result = run_sensitivity_analysis(config)
        expected = simulate_policy(config, "Baseline")["metrics"]["expected_loss_pkr"]
        np.testing.assert_allclose(result["Expected loss - base (PKR)"], expected)

    def test_parameter_ranges_are_ordered_and_nonnegative(self):
        config = SimulationConfig(
            simulations=500, delay_mean_days=0.0, ambient_temperature_c=0.0,
            annual_price_volatility=0.0, jump_event_rate=0.0, base_transit_days=0.0,
            inland_base_days=0.0, port_base_days=0.0, sea_base_days=0.0,
            sea_temperature_c=0.0,
        )
        for _, _, low, high in sensitivity_parameter_ranges(config):
            self.assertGreaterEqual(low, 0.0)
            self.assertGreaterEqual(high, low)

    def test_route_time_sensitivity_scales_all_stages(self):
        config = SimulationConfig(simulations=500)
        changed = _scenario_config(config, "base_transit_days", 10.0)
        self.assertAlmostEqual(
            changed.inland_base_days + changed.port_base_days + changed.sea_base_days,
            10.0,
        )
        self.assertAlmostEqual(changed.inland_base_days / 10.0, 0.25)
        self.assertAlmostEqual(changed.port_base_days / 10.0, 0.1875)

    def test_results_are_sorted_by_absolute_impact(self):
        config = SimulationConfig(simulations=500, seed=33)
        result = run_sensitivity_analysis(config)
        impacts = result["Maximum absolute change (PKR)"].to_numpy()
        self.assertTrue(np.all(impacts[:-1] <= impacts[1:]))


if __name__ == "__main__":
    unittest.main()
