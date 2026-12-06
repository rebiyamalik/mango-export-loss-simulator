import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from synthetic_data import generate_synthetic_dataset


class SyntheticDataTests(unittest.TestCase):
    def test_reproducible(self):
        a, at = generate_synthetic_dataset(12, 9)
        b, bt = generate_synthetic_dataset(12, 9)
        self.assertTrue(a.equals(b))
        self.assertTrue(at.equals(bt))

    def test_schema_and_explicit_labels(self):
        shipments, temperatures = generate_synthetic_dataset(5, 1)
        self.assertEqual(len(shipments), 5)
        self.assertEqual(len(temperatures), 20)
        self.assertTrue((shipments["data_status"] == "SYNTHETIC_NOT_OBSERVED").all())
        self.assertTrue((temperatures["data_status"] == "SYNTHETIC_NOT_OBSERVED").all())
        self.assertTrue((shipments["record_source"] == "SYNTHETIC_DEMO_ONLY").all())

    def test_quantity_constraints(self):
        shipments, _ = generate_synthetic_dataset(100, 2)
        self.assertTrue((shipments["quantity_kg"] > 0).all())
        self.assertTrue((shipments["unsaleable_kg"] >= 0).all())
        self.assertTrue((shipments["downgraded_kg"] >= 0).all())
        self.assertTrue(((shipments["unsaleable_kg"] + shipments["downgraded_kg"]) <= shipments["quantity_kg"] * 0.3501).all())

    def test_invalid_size_rejected(self):
        for n in (0, -1, 10001, 2.5):
            with self.assertRaises(ValueError):
                generate_synthetic_dataset(n, 1)


if __name__ == "__main__":
    unittest.main()
