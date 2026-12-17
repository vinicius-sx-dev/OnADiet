"""Food safety and energy checks for a candidate menu."""

from collections.abc import Mapping, Sequence
from decimal import Decimal

from onadiet.catalog import Recipe
from onadiet.engine import validate_daily_energy


def validate_daily_menu(
    selections: Sequence[tuple[str, Decimal]],
    reviewed_catalog: Mapping[str, Recipe],
    verified_restrictions: frozenset[str] | None,
    approved_bounds: tuple[Decimal, Decimal] | None,
) -> Decimal:
    if verified_restrictions is None:
        raise ValueError("verified_restrictions_required")

    energy_catalog = {}
    for recipe_id, _ in selections:
        recipe = reviewed_catalog.get(recipe_id)
        if recipe is None:
            raise ValueError("unknown_or_unreviewed_recipe")
        if not recipe.ingredient_tags:
            raise ValueError("missing_ingredient_data")
        for tags in recipe.ingredient_tags:
            if tags is None:
                raise ValueError("unknown_ingredient_restrictions")
            if verified_restrictions.intersection(tags):
                raise ValueError("incompatible_ingredient")
        energy_catalog[recipe_id] = recipe.kcal_per_portion

    return validate_daily_energy(selections, energy_catalog, approved_bounds)
