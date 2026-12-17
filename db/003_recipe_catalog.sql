BEGIN;

CREATE TABLE recipe_versions (
    id uuid PRIMARY KEY,
    name text NOT NULL CHECK (btrim(name) <> ''),
    preparation text NOT NULL CHECK (btrim(preparation) <> ''),
    kcal_per_portion numeric(10, 3) NOT NULL CHECK (kcal_per_portion > 0 AND kcal_per_portion < 'Infinity'::numeric),
    nutrition_source text NOT NULL CHECK (btrim(nutrition_source) <> ''),
    reviewed_at timestamptz
);

CREATE TABLE recipe_ingredients (
    recipe_version_id uuid NOT NULL REFERENCES recipe_versions(id),
    position integer NOT NULL CHECK (position > 0),
    name text NOT NULL CHECK (btrim(name) <> ''),
    grams numeric(10, 3) NOT NULL CHECK (grams > 0 AND grams < 'Infinity'::numeric),
    -- NULL = unknown. Empty array = reviewed with no restriction tags.
    restriction_tags text[] CHECK (array_position(restriction_tags, NULL) IS NULL),
    PRIMARY KEY (recipe_version_id, position)
);

COMMIT;
