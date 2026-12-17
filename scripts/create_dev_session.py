"""Issue a short-lived session for a synthetic local account."""

import hashlib
import os
import secrets
from uuid import uuid4

import psycopg


def main() -> None:
    account_id = uuid4()
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode("ascii")).digest()
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        connection.execute(
            "INSERT INTO accounts (id, identity_subject) VALUES (%s, %s)",
            (account_id, f"synthetic:{account_id}"),
        )
        connection.execute(
            "INSERT INTO account_sessions VALUES (%s, %s, now() + interval '1 hour')",
            (digest, account_id),
        )
    print(token)


if __name__ == "__main__":
    main()
