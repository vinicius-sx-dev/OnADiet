BEGIN;

CREATE TABLE assessment_reviews (
    account_id uuid NOT NULL,
    assessment_revision integer NOT NULL,
    reviewer_reference text NOT NULL CHECK (btrim(reviewer_reference) <> ''),
    reviewed_at timestamptz NOT NULL DEFAULT now(),
    verified_restrictions text[] NOT NULL
        CHECK (array_position(verified_restrictions, NULL) IS NULL),
    kcal_min numeric(10, 3) NOT NULL CHECK (kcal_min > 0 AND kcal_min < 'Infinity'::numeric),
    kcal_max numeric(10, 3) NOT NULL CHECK (kcal_max >= kcal_min AND kcal_max < 'Infinity'::numeric),
    revoked_at timestamptz,
    PRIMARY KEY (account_id, assessment_revision),
    FOREIGN KEY (account_id, assessment_revision)
        REFERENCES assessments(account_id, revision) ON DELETE CASCADE
);

COMMIT;
