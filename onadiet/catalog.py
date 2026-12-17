"""Trusted catalog data for food restriction checks."""

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from psycopg import Connection


@dataclass(frozen=True)
class Recipe:
    kcal_per_portion: Decimal
    ingredient_tags: tuple[frozenset[str] | None, ...]


def load_reviewed_recipes(connection: Connection, ids: list[UUID]) -> dict[str, Recipe]:
    rows = connection.execute(
        """
        SELECT r.id, r.kcal_per_portion,
               jsonb_agg(i.restriction_tags ORDER BY i.position)
        FROM recipe_versions r
        JOIN recipe_ingredients i ON i.recipe_version_id = r.id
        WHERE r.reviewed_at IS NOT NULL AND r.id = ANY(%s)
        GROUP BY r.id
        """,
        (ids,),
    )
    return {
        str(recipe_id): Recipe(
            kcal, tuple(None if tags is None else frozenset(tags) for tags in ingredients)
        )
        for recipe_id, kcal, ingredients in rows
    }
