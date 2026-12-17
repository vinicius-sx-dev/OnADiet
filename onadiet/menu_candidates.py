"""Validate a candidate using the latest assessment and its recorded review."""

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from psycopg import Connection
from pydantic import BaseModel, ConfigDict, Field

from onadiet.catalog import load_reviewed_recipes
from onadiet.meal_validation import validate_daily_menu


class MenuItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recipe_id: UUID
    portions: Decimal = Field(gt=0, max_digits=6, decimal_places=3)


class MenuCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    assessment_revision: int = Field(gt=0, le=2147483647)
    meals: Annotated[list[MenuItem], Field(min_length=1, max_length=30)]


class MenuCheck(BaseModel):
    assessment_revision: int
    total_kcal: Decimal


def check_menu(connection: Connection, account: UUID, candidate: MenuCandidate) -> MenuCheck:
    # Share the account lock used by questionnaire submissions.
    owner = connection.execute(
        "SELECT id FROM accounts WHERE id = %s FOR UPDATE", (account,),
    ).fetchone()
    if not owner:
        raise ValueError("account_unavailable")

    row = connection.execute(
        """
        SELECT a.answers, r.verified_restrictions, r.kcal_min, r.kcal_max
        FROM assessments a
        JOIN assessment_reviews r
          ON r.account_id = a.account_id AND r.assessment_revision = a.revision
        WHERE a.account_id = %s AND a.revision = %s AND r.revoked_at IS NULL
          AND a.revision = (
              SELECT MAX(revision) FROM assessments WHERE account_id = a.account_id
          )
        FOR SHARE OF r
        """,
        (account, candidate.assessment_revision),
    ).fetchone()
    if row is None:
        raise ValueError("current_review_required")
    answers, restrictions, lower, upper = row
    age = answers.get("age")
    if type(age) is not int or age < 18:
        raise ValueError("outside_pilot")

    ids = [meal.recipe_id for meal in candidate.meals]
    catalog = load_reviewed_recipes(connection, ids)
    total = validate_daily_menu(
        [(str(meal.recipe_id), meal.portions) for meal in candidate.meals],
        catalog, frozenset(restrictions), (lower, upper),
    )
    return MenuCheck(assessment_revision=candidate.assessment_revision, total_kcal=total)
