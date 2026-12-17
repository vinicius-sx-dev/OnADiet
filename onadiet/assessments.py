from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Restriction = Annotated[str, Field(min_length=1, max_length=100)]


class Answers(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)

    age: int | None = Field(default=None, ge=0, le=120)
    goal: Literal["lose_weight", "maintain", "improve_fitness", "gain_strength"] | None = None
    food_restrictions: list[Restriction] | None = Field(default=None, max_length=30)
    exercise_limitation_reported: bool | None = None
    weekly_training_days: int | None = Field(default=None, ge=0, le=7)


def triage(answers: Answers) -> str:
    if answers.age is not None and answers.age < 18:
        return "outside_pilot"
    if answers.exercise_limitation_reported is True:
        return "professional_review_required"
    if any(value is None for value in answers.model_dump().values()):
        return "needs_information"
    return "ready_for_review"
