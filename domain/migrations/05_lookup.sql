CREATE TABLE lookups (
    lookup TEXT PRIMARY KEY,
    coast TEXT NOT NULL REFERENCES coasts(coast),
    prefix TEXT NOT NULL,
    near_x INTEGER NOT NULL,
    near_y INTEGER NOT NULL,
    day INTEGER NOT NULL,
    radius INTEGER NOT NULL CHECK(radius>0),
    resolved TEXT REFERENCES sightings(sighting),
    sighting_rev INTEGER,
    coast_rev INTEGER,
    through_seq INTEGER,
    state TEXT NOT NULL DEFAULT 'located' CHECK(state IN ('located','needs_review'))
);
