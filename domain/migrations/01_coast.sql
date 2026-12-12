CREATE TABLE IF NOT EXISTS demo_manifest (
    fixture TEXT PRIMARY KEY,
    installed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE coasts (
    coast TEXT PRIMARY KEY,
    sector TEXT NOT NULL,
    west INTEGER NOT NULL,
    east INTEGER NOT NULL CHECK(east>=west),
    low INTEGER NOT NULL,
    high INTEGER NOT NULL CHECK(high>=low),
    daily_limit INTEGER NOT NULL CHECK(daily_limit>0),
    revision INTEGER NOT NULL DEFAULT 1,
    policy TEXT NOT NULL DEFAULT 'survey' CHECK(policy IN ('survey','suspended'))
);
