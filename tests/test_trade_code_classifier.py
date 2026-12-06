import unittest

from src.trade_code_classifier import (
    classify_trade_code,
    require_mango_specific_code,
)


class TradeCodeClassifierTests(unittest.TestCase):
    def test_hs6_aggregate_is_not_mango_specific(self):
        result = classify_trade_code("080450")
        self.assertFalse(result.mango_specific)
        self.assertEqual(result.data_status, "mixed_commodity_aggregate")
        with self.assertRaises(ValueError):
            require_mango_specific_code("080450")

    def test_pakistan_mango_pct_code_is_mango_specific(self):
        result = require_mango_specific_code("08045020")
        self.assertTrue(result.mango_specific)
        self.assertEqual(result.commodity_group, "mango")

    def test_tipp_extended_code_is_supported(self):
        result = require_mango_specific_code("080450200000")
        self.assertTrue(result.mango_specific)

    def test_guava_and_mangosteen_are_not_mango(self):
        self.assertFalse(classify_trade_code("08045010").mango_specific)
        self.assertFalse(classify_trade_code("08045030").mango_specific)

    def test_frozen_mango_and_pulp_are_mango_products(self):
        self.assertTrue(classify_trade_code("08045040").mango_specific)
        self.assertTrue(classify_trade_code("08045050").mango_specific)

    def test_unknown_subcode_is_rejected(self):
        with self.assertRaises(ValueError):
            require_mango_specific_code("08045099")

    def test_formatted_code_is_normalized(self):
        result = require_mango_specific_code("0804.5020")
        self.assertEqual(result.normalized_code, "08045020")


if __name__ == "__main__":
    unittest.main()
