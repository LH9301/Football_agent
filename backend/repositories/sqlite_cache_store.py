import json
import sqlite3
from typing import Any, Optional


class SQLiteCacheStore:
    """Persists API enrichment payloads in SQLite to respect Sportmonks 180-call limit."""

    def __init__ ( self, sqlite_db_path: str = "database/liga_mx.db" ) -> None:
        self.sqlite_db_path: str = sqlite_db_path

    def get ( self, cache_key: str ) -> Optional [ Any ]:
        connection = sqlite3.connect ( self.sqlite_db_path )
        cursor = connection.cursor ( )
        cursor.execute (
            "SELECT payload_json FROM api_team_stats_cache WHERE cache_key = ?",
            ( cache_key, )
        )
        row = cursor.fetchone ( )
        connection.close ( )

        if row and row [ 0 ]:
            return json.loads ( row [ 0 ] )
        return None

    def save ( self, cache_key: str, payload: Any, team_name: str = "LigaMX", season_id: str = "current", round_number: str = "0", provider: str = "sportmonks" ) -> None:
        connection = sqlite3.connect ( self.sqlite_db_path )
        cursor = connection.cursor ( )
        serialized_payload: str = json.dumps ( payload, ensure_ascii = False )
        cursor.execute (
            """
            INSERT OR REPLACE INTO api_team_stats_cache (
                cache_key, team_name, season_id, round_number, provider, payload_json
            ) VALUES ( ?, ?, ?, ?, ?, ? )
            """,
            ( cache_key, team_name, season_id, round_number, provider, serialized_payload )
        )
        connection.commit ( )
        connection.close ( )