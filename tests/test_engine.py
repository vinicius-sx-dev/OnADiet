import unittest
from decimal import Decimal as D

from onadiet.engine import validate_daily_energy


class EnergyTests(unittest.TestCase):
    # Synthetic values for regression testing, not a nutritional policy.
    bounds = (D("1500"), D("2200"))
    catalog = {"meal": D("500")}

    def test_rejects_a_500_kcal_day(self):
        with self.assertRaisesRegex(ValueError, "energy_outside_bounds"):
            validate_daily_energy([("meal", D("1"))], self.catalog, self.bounds)

    def test_rejects_missing_approval_and_unknown_catalog_id(self):
        for recipe, bounds, error in (
            ("meal", None, "approved_bounds_required"),
            ("invented", self.bounds, "invalid_recipe_or_portion"),
            ("meal", (D("NaN"), D("2200")), "invalid_bounds"),
        ):
            with self.subTest(recipe=recipe, bounds=bounds):
                with self.assertRaisesRegex(ValueError, error):
                    validate_daily_energy([(recipe, D("3"))], self.catalog, bounds)

    def test_recalculates_from_catalog(self):
        self.assertEqual(
            validate_daily_energy([("meal", D("3.5"))], self.catalog, self.bounds),
            D("1750"),
        )
