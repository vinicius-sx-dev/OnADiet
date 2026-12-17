BEGIN;

CREATE TABLE accounts (
    id uuid PRIMARY KEY,
    identity_subject text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE assessments (
    account_id uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    revision integer NOT NULL CHECK (revision > 0),
    schema_version integer NOT NULL CHECK (schema_version > 0),
    answers jsonb NOT NULL CHECK (jsonb_typeof(answers) = 'object'),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (account_id, revision)
);

COMMIT;
