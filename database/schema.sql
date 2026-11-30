-- Relational schema for Liga MX Historical & API Cache Database (SQLite)

CREATE TABLE IF NOT EXISTS matches (
    match_id TEXT PRIMARY KEY,
    date TEXT NOT NULL,
    season TEXT NOT NULL,
    round TEXT,
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL,
    home_score INTEGER NOT NULL,
    away_score INTEGER NOT NULL,
    home_ht_score INTEGER,
    away_ht_score INTEGER,
    result TEXT NOT NULL CHECK ( result IN ( 'H', 'D', 'A' ) ),
    venue_name TEXT,
    referee TEXT,
    data_source TEXT NOT NULL DEFAULT 'historical_csv',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE ( date, home_team, away_team )
);

CREATE INDEX IF NOT EXISTS idx_matches_date ON matches ( date );
CREATE INDEX IF NOT EXISTS idx_matches_teams ON matches ( home_team, away_team );
CREATE INDEX IF NOT EXISTS idx_matches_season ON matches ( season );

CREATE TABLE IF NOT EXISTS api_team_stats_cache (
    cache_key TEXT PRIMARY KEY,
    team_name TEXT NOT NULL,
    season_id TEXT NOT NULL,
    round_number TEXT NOT NULL,
    provider TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    fetched_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS upcoming_fixtures (
    fixture_id TEXT PRIMARY KEY,
    date TEXT NOT NULL,
    kickoff_time TEXT,
    season TEXT,
    round TEXT,
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL,
    venue_name TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS prediction_logs (
    prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fixture_id TEXT NOT NULL,
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL,
    prob_home_win REAL NOT NULL,
    prob_draw REAL NOT NULL,
    prob_away_win REAL NOT NULL,
    confidence_level TEXT NOT NULL,
    model_version TEXT NOT NULL,
    llm_explanation TEXT,
    generated_at TEXT DEFAULT CURRENT_TIMESTAMP
);