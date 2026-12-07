import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from model_verification import run_model_verification
from monte_carlo import SimulationConfig


class ModelVerificationTests(unittest.TestCase):
    def test_default_configuration_verification_checks_pass(self):
        report = run_model_verification(SimulationConfig(simulations=500, seed=41), n_checks=50000)
        self.assertEqual(len(report), 7)
        self.assertTrue((report["Status"] == "PASS").all(), report.to_string())

    def test_verification_is_reproducible(self):
        config = SimulationConfig(simulations=500, seed=42)
        first = run_model_verification(config, n_checks=20000)
        second = run_model_verification(config, n_checks=20000)
        np.testing.assert_allclose(first["Observed"], second["Observed"])
        self.assertEqual(first["Status"].tolist(), second["Status"].tolist())

    def test_zero_delay_and_zero_disruption_are_supported(self):
        config = SimulationConfig(
            simulations=500, delay_mean_days=0, delay_std_days=0,
            jump_event_rate=0, annual_price_volatility=0,
        )
        report = run_model_verification(config, n_checks=10000)
        self.assertTrue((report["Status"] == "PASS").all(), report.to_string())

    def test_invalid_check_count_is_rejected(self):
        with self.assertRaises(ValueError):
            run_model_verification(SimulationConfig(), n_checks=999)

    def test_invalid_configuration_is_rejected(self):
        with self.assertRaises(ValueError):
            run_model_verification(SimulationConfig(jump_event_rate=11))


if __name__ == "__main__":
    unittest.main()
