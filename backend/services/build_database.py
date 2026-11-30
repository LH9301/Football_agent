import os
import sqlite3
import unicodedata
import pandas as pd
from typing import Dict, Any


TEAM_NAME_NORMALIZATION_MAP: Dict [ str, str ] = {
    "america": "Club America",
    "club america": "Club America",
    "cf america": "Club America",
    "queretaro": "Queretaro",
    "queretaro fc": "Queretaro",
    "atletico san luis": "Atletico San Luis",
    "atletico de san luis": "Atletico San Luis",
    "leon": "Leon",
    "club leon": "Leon",
    "juarez": "FC Juarez",
    "fc juarez": "FC Juarez",
    "mazatlan": "Mazatlan FC",
    "mazatlan fc": "Mazatlan FC",
    "pumas": "UNAM Pumas",
    "unam": "UNAM Pumas",
    "pumas unam": "UNAM Pumas",
    "tigres": "Tigres UANL",
    "tigres uanl": "Tigres UANL",
    "monterrey": "CF Monterrey",
    "cf monterrey": "CF Monterrey",
    "rayados": "CF Monterrey",
    "chivas": "CD Guadalajara",
    "guadalajara": "CD Guadalajara",
    "cd guadalajara": "CD Guadalajara",
    "toluca": "Deportivo Toluca",
    "deportivo toluca": "Deportivo Toluca",
    "pachuca": "CF Pachuca",
    "cf pachuca": "CF Pachuca",
    "santos": "Santos Laguna",
    "santos laguna": "Santos Laguna",
    "cruz azul": "Cruz Azul",
    "atlas": "Atlas FC",
    "atlas fc": "Atlas FC",
    "puebla": "Club Puebla",
    "club puebla": "Club Puebla",
    "necaxa": "Club Necaxa",
    "club necaxa": "Club Necaxa",
    "tijuana": "Club Tijuana",
    "xolos": "Club Tijuana",
    "club tijuana": "Club Tijuana"
}


def normalize_team_name ( raw_name: Any ) -> str:
    if pd.isna ( raw_name ):
        return "Unknown"
    cleaned: str = str ( raw_name ).strip ( )
    # Remove accents for lookup matching
    ascii_key: str = unicodedata.normalize ( "NFKD", cleaned ).encode ( "ascii", "ignore" ).decode ( "utf-8" ).lower ( )
    return TEAM_NAME_NORMALIZATION_MAP.get ( ascii_key, cleaned )


def derive_match_result ( home_score: int, away_score: int ) -> str:
    if home_score > away_score:
        return "H"
    elif home_score < away_score:
        return "A"
    return "D"


def clean_and_build_sqlite_database (
    raw_csv_path: str = "data/raw/2016-2022_liga_mx.csv",
    processed_csv_path: str = "data/processed/cleaned_liga_mx.csv",
    schema_sql_path: str = "database/schema.sql",
    sqlite_db_path: str = "database/liga_mx.db"
) -> Dict [ str, Any ]:
    if not os.path.exists ( raw_csv_path ):
        raise FileNotFoundError ( f"Raw historical CSV not found at: {raw_csv_path}" )

    df: pd.DataFrame = pd.read_csv ( raw_csv_path )

    # 1. Clean dates and drop rows missing core match fields
    df [ "date" ] = pd.to_datetime ( df [ "date" ], errors = "coerce" ).dt.strftime ( "%Y-%m-%d" )
    df = df.dropna ( subset = [ "date", "home_team", "away_team", "home_score", "away_score" ] ).copy ( )

    # 2. Standardize team names across historical CSV and API conventions
    df [ "home_team" ] = df [ "home_team" ].apply ( normalize_team_name )
    df [ "away_team" ] = df [ "away_team" ].apply ( normalize_team_name )

    # 3. Cast scores to integers and verify result labels (H / D / A)
    df [ "home_score" ] = df [ "home_score" ].astype ( int )
    df [ "away_score" ] = df [ "away_score" ].astype ( int )
    df [ "result" ] = [
        derive_match_result ( h, a ) for h, a in zip ( df [ "home_score" ], df [ "away_score" ] )
    ]

    # 4. Ensure unique match_id and deduplicate by date + teams
    df [ "match_id" ] = df [ "match_id" ].astype ( str ).str.strip ( )
    df = df.drop_duplicates ( subset = [ "date", "home_team", "away_team" ] )
    df = df.sort_values ( by = "date" ).reset_index ( drop = True )
    df [ "data_source" ] = "historical_csv"

    # Save cleaned CSV backup
    os.makedirs ( os.path.dirname ( processed_csv_path ), exist_ok = True )
    df.to_csv ( processed_csv_path, index = False )

    # 5. Initialize SQLite database using schema.sql
    os.makedirs ( os.path.dirname ( sqlite_db_path ), exist_ok = True )
    connection = sqlite3.connect ( sqlite_db_path )
    cursor = connection.cursor ( )

    with open ( schema_sql_path, "r", encoding = "utf-8" ) as schema_file:
        cursor.executescript ( schema_file.read ( ) )

    insert_sql: str = """
        INSERT OR REPLACE INTO matches (
            match_id, date, season, round, home_team, away_team,
            home_score, away_score, home_ht_score, away_ht_score,
            result, venue_name, referee, data_source
        ) VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? )
    """

    records_to_insert = [ ]
    for _, row in df.iterrows ( ):
        home_ht = int ( row [ "home_ht_score" ] ) if pd.notna ( row [ "home_ht_score" ] ) else None
        away_ht = int ( row [ "away_ht_score" ] ) if pd.notna ( row [ "away_ht_score" ] ) else None
        round_val = str ( row [ "round" ] ) if pd.notna ( row [ "round" ] ) else None
        venue_val = str ( row [ "venue_name" ] ) if pd.notna ( row [ "venue_name" ] ) else None
        referee_val = str ( row [ "referee" ] ) if pd.notna ( row [ "referee" ] ) else None

        records_to_insert.append ( (
            row [ "match_id" ],
            row [ "date" ],
            str ( row [ "season" ] ),
            round_val,
            row [ "home_team" ],
            row [ "away_team" ],
            int ( row [ "home_score" ] ),
            int ( row [ "away_score" ] ),
            home_ht,
            away_ht,
            row [ "result" ],
            venue_val,
            referee_val,
            row [ "data_source" ]
        ) )

    cursor.executemany ( insert_sql, records_to_insert )
    connection.commit ( )
    connection.close ( )

    seasons_list = sorted ( df [ "season" ].astype ( str ).unique ( ).tolist ( ) )
    summary: Dict [ str, Any ] = {
        "database_path": sqlite_db_path,
        "processed_csv_path": processed_csv_path,
        "total_clean_records": len ( df ),
        "seasons_count": len ( seasons_list ),
        "seasons": seasons_list
    }
    print ( f"Database built successfully: {summary}" )
    return summary


if __name__ == "__main__":
    clean_and_build_sqlite_database ( )