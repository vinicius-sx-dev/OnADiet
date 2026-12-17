import unittest
from decimal import Decimal as D

from onadiet.catalog import Recipe
from onadiet.meal_validation import validate_daily_menu


class MenuTests(unittest.TestCase):
    def test_rejects_unsafe_and_unknown_inputs(self):
        for recipe, restrictions, error in (
            (None, frozenset(), "unknown_or_unreviewed_recipe"),
            (Recipe(D("500"), (None,)), frozenset(), "unknown_ingredient_restrictions"),
            (Recipe(D("500"), (frozenset({"milk"}),)), frozenset({"milk"}), "incompatible_ingredient"),
            (Recipe(D("500"), (frozenset(),)), None, "verified_restrictions_required"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                validate_daily_menu(
                    [("recipe", D("3"))], {"recipe": recipe} if recipe else {},
                    restrictions, (D("1500"), D("2200")),
                )

    def test_compatible_recipe_still_requires_energy_validation(self):
        catalog = {"recipe": Recipe(D("500"), (frozenset(),))}
        bounds = (D("1500"), D("2200"))
        with self.assertRaisesRegex(ValueError, "energy_outside_bounds"):
            validate_daily_menu([("recipe", D("1"))], catalog, frozenset({"milk"}), bounds)
        self.assertEqual(
            validate_daily_menu([("recipe", D("3"))], catalog, frozenset({"milk"}), bounds),
            D("1500"),
        )
