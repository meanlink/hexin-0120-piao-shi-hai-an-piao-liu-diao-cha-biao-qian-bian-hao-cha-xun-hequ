CREATE TABLE tags (
    tag TEXT PRIMARY KEY,
    coast TEXT NOT NULL REFERENCES coasts(coast),
    material TEXT NOT NULL CHECK(material IN ('polymer','wood','paper')),
    batch TEXT NOT NULL,
    pattern TEXT NOT NULL,
    serial INTEGER NOT NULL DEFAULT 1,
    state TEXT NOT NULL DEFAULT 'listed' CHECK(state IN ('listed','scrapped')),
    UNIQUE(coast,batch,pattern)
);
