import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from monte_carlo import SimulationConfig, STAGE_NAMES, simulate_policy


class RouteStageTests(unittest.TestCase):
    def make_config(self, **kwargs):
        values = dict(
            simulations=2000, seed=71, base_transit_days=8.0,
            inland_base_days=2.0, port_base_days=1.5, sea_base_days=4.5,
        )
        values.update(kwargs)
        return SimulationConfig(**values)

    def test_stage_durations_sum_to_total_transit(self):
        result = simulate_policy(self.make_config())
        self.assertEqual(tuple(result["stage_names"]), STAGE_NAMES)
        np.testing.assert_allclose(result["stage_days"].sum(axis=1), result["transit_days"])
        self.assertEqual(result["stage_days"].shape, (2000, 3))

    def test_stage_delay_components_sum_to_route_delay(self):
        result = simulate_policy(self.make_config())
        np.testing.assert_allclose(
            result["stage_delay_days"].sum(axis=1),
            result["transport_delay_days"],
        )
        self.assertTrue(np.all(result["stage_delay_days"] >= 0))

    def test_stage_delay_means_reconcile_to_aggregate_mean(self):
        result = simulate_policy(self.make_config(delay_mean_days=3.0, delay_std_days=1.2))
        means = result["stage_delay_days"].mean(axis=0)
        np.testing.assert_allclose(means, [1.5, 0.9, 0.6], atol=0.08)

    def test_sea_temperature_is_separate_from_inland_and_port(self):
        result = simulate_policy(self.make_config(
            ambient_temperature_c=30.0, sea_temperature_c=7.0
        ))
        means = result["stage_temperature_c"].mean(axis=0)
        self.assertGreater(means[0], means[2] + 15)
        self.assertGreater(means[1], means[2] + 15)

    def test_faster_policy_never_increases_stage_delay(self):
        config = self.make_config()
        baseline = simulate_policy(config, "Baseline")
        faster = simulate_policy(config, "Faster transport")
        self.assertTrue(np.all(faster["stage_delay_days"] <= baseline["stage_delay_days"] + 1e-12))
        self.assertTrue(np.all(faster["stage_days"].sum(axis=1) <= baseline["stage_days"].sum(axis=1) + 1e-12))

    def test_stage_durations_must_match_configured_total(self):
        with self.assertRaises(ValueError):
            simulate_policy(self.make_config(base_transit_days=9.0))

    def test_zero_base_duration_remains_valid(self):
        result = simulate_policy(self.make_config(
            base_transit_days=0.0, inland_base_days=0.0,
            port_base_days=0.0, sea_base_days=0.0,
            delay_mean_days=0.0, delay_std_days=0.0, jump_event_rate=0.0,
        ))
        self.assertTrue(np.all(result["transit_days"] == 0))


if __name__ == "__main__":
    unittest.main()
