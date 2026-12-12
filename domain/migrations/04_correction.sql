CREATE TABLE corrections (
    correction TEXT PRIMARY KEY,
    sighting TEXT NOT NULL REFERENCES sightings(sighting),
    old_revision INTEGER NOT NULL,
    x INTEGER NOT NULL,
    y INTEGER NOT NULL,
    reason TEXT NOT NULL,
    original_x INTEGER,
    original_y INTEGER,
    state TEXT NOT NULL DEFAULT 'effective' CHECK(state IN ('effective','reverted')),
    rev INTEGER NOT NULL DEFAULT 1,
    UNIQUE(sighting,old_revision)
);
