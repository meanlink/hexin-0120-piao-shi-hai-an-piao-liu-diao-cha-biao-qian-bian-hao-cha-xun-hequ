CREATE TABLE sightings (
    sighting TEXT PRIMARY KEY,
    tag TEXT NOT NULL REFERENCES tags(tag),
    coast TEXT NOT NULL REFERENCES coasts(coast),
    sequence INTEGER NOT NULL CHECK(sequence>0),
    day INTEGER NOT NULL,
    x INTEGER NOT NULL,
    y INTEGER NOT NULL,
    certainty INTEGER NOT NULL CHECK(certainty BETWEEN 0 AND 100),
    surveyor TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 1,
    tag_serial INTEGER NOT NULL DEFAULT 1,
    coast_revision INTEGER NOT NULL DEFAULT 1,
    UNIQUE(coast,sequence)
);
