"""Validate a single day against trusted catalog and approved case bounds."""

from collections.abc import Mapping, Sequence
from decimal import Decimal


def positive(value: Decimal) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value > 0


def validate_daily_energy(
    selections: Sequence[tuple[str, Decimal]],
    catalog_kcal_per_portion: Mapping[str, Decimal],
    approved_bounds: tuple[Decimal, Decimal] | None,
) -> Decimal:
    """Return the recalculated total or reject an invalid candidate."""
    if approved_bounds is None:
        raise ValueError("approved_bounds_required")
    lower, upper = approved_bounds
    if not positive(lower) or not positive(upper) or lower > upper:
        raise ValueError("invalid_bounds")
    if not selections:
        raise ValueError("empty_day")

    total = Decimal(0)
    for recipe_id, portions in selections:
        kcal = catalog_kcal_per_portion.get(recipe_id)
        if kcal is None or not positive(kcal) or not positive(portions):
            raise ValueError("invalid_recipe_or_portion")
        total += kcal * portions

    if not lower <= total <= upper:
        raise ValueError("energy_outside_bounds")
    return total
