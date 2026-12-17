import hashlib
import os
import re
from datetime import datetime
from typing import Annotated
from uuid import UUID

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg.types.json import Jsonb
from pydantic import BaseModel

from onadiet.assessments import Answers, triage
from onadiet.menu_candidates import MenuCandidate, MenuCheck, check_menu


app = FastAPI(title="OnADiet")
bearer = HTTPBearer(auto_error=False)


class Assessment(BaseModel):
    revision: int
    schema_version: int
    created_at: datetime
    answers: Answers
    triage_status: str


def database():
    dsn = os.getenv("DATABASE_URL")
    if not dsn:
        raise HTTPException(503, "Database unavailable")
    try:
        with psycopg.connect(dsn, connect_timeout=5) as connection:
            yield connection
    except (psycopg.OperationalError, psycopg.InterfaceError):
        raise HTTPException(503, "Database unavailable") from None


def current_account(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    response: Response,
    connection: Annotated[psycopg.Connection, Depends(database, scope="function")],
) -> UUID:
    response.headers["Cache-Control"] = "no-store"
    if credentials and re.fullmatch(r"[A-Za-z0-9_-]{43}", credentials.credentials):
        digest = hashlib.sha256(credentials.credentials.encode("ascii")).digest()
        row = connection.execute(
            "SELECT account_id FROM account_sessions "
            "WHERE token_digest = %s AND expires_at > now()",
            (digest,),
        ).fetchone()
        if row:
            return row[0]
    raise HTTPException(401, "Invalid or expired session", headers={"WWW-Authenticate": "Bearer"})


Connection = Annotated[psycopg.Connection, Depends(database, scope="function")]
Account = Annotated[UUID, Depends(current_account)]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/assessments", status_code=201)
def create_assessment(answers: Answers, account: Account, connection: Connection) -> Assessment:
    # Serialize writes per account so concurrent submissions get distinct revisions.
    owner = connection.execute("SELECT id FROM accounts WHERE id = %s FOR UPDATE", (account,)).fetchone()
    if not owner:
        raise HTTPException(401, "Account unavailable")
    revision, created_at = connection.execute(
        """
        INSERT INTO assessments (account_id, revision, schema_version, answers)
        SELECT %s, COALESCE(MAX(revision), 0) + 1, 1, %s
        FROM assessments WHERE account_id = %s
        RETURNING revision, created_at
        """,
        (account, Jsonb(answers.model_dump()), account),
    ).fetchone()
    return Assessment(
        revision=revision, schema_version=1, created_at=created_at,
        answers=answers, triage_status=triage(answers),
    )


@app.get("/assessments")
def list_assessments(account: Account, connection: Connection, before: int | None = None) -> list[Assessment]:
    rows = connection.execute(
        """
        SELECT revision, schema_version, answers, created_at FROM assessments
        WHERE account_id = %s AND revision < %s
        ORDER BY revision DESC LIMIT 50
        """,
        (account, before if before is not None else 2147483648),
    )
    result = []
    for revision, schema_version, payload, created_at in rows:
        answers = Answers.model_validate(payload)
        result.append(Assessment(
            revision=revision, schema_version=schema_version, created_at=created_at,
            answers=answers, triage_status=triage(answers),
        ))
    return result


@app.post("/menu-candidates/validate")
def validate_candidate(candidate: MenuCandidate, account: Account, connection: Connection) -> MenuCheck:
    try:
        return check_menu(connection, account, candidate)
    except ValueError as error:
        code = str(error)
        status = 409 if code in {"account_unavailable", "current_review_required", "outside_pilot"} else 422
        raise HTTPException(status, code) from None
