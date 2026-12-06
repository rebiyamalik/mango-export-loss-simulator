import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from monte_carlo import SimulationConfig, simulate_policy
from risk_metrics import calculate_risk_metrics

class MonteCarloTests(unittest.TestCase):
    def test_reproducible(self):
        c = SimulationConfig(simulations=1000, seed=7)
        a = simulate_policy(c)["losses"]
        b = simulate_policy(c)["losses"]
        self.assertTrue((a == b).all())

    def test_policies_produce_finite_nonnegative_losses(self):
        c = SimulationConfig(simulations=1000)
        for policy in ("Baseline", "Faster transport", "Improved cold chain", "Backup logistics", "Combined strategy"):
            r = simulate_policy(c, policy)
            self.assertTrue((r["losses"] >= 0).all())
            self.assertTrue(r["metrics"]["expected_loss_pkr"] >= 0)

    def test_invalid_config_rejected(self):
        with self.assertRaises(ValueError):
            simulate_policy(SimulationConfig(quantity_kg=0))

    def test_cvar_is_at_least_var(self):
        m = calculate_risk_metrics([1,2,3,4,5,6,7,8,9,10], .9)
        self.assertGreaterEqual(m["cvar_pkr"], m["var_pkr"])

if __name__ == "__main__":
    unittest.main()
