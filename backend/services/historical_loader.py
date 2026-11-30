import os
import pandas as pd
from typing import Dict, Any, List


EXPECTED_CSV_COLUMNS: List [ str ] = [
    "match_id",
    "date",
    "season",
    "round",
    "home_team",
    "away_team",
    "home_score",
    "away_score",
    "home_ht_score",
    "away_ht_score",
    "result",
    "venue_name",
    "referee"
]


def inspect_and_load_liga_mx_csv ( csv_path: str = "data/raw/2016-2022_liga_mx.csv" ) -> Dict [ str, Any ]:
    # Verify that the historical CSV dataset exists at the expected project path
    if not os.path.exists ( csv_path ):
        raise FileNotFoundError ( f"Historical dataset not found at: {csv_path}" )

    matches_df: pd.DataFrame = pd.read_csv ( csv_path )

    # Validate required schema columns
    missing_columns: List [ str ] = [
        col for col in EXPECTED_CSV_COLUMNS if col not in matches_df.columns
    ]
    if missing_columns:
        raise ValueError ( f"Missing expected columns in Liga MX dataset: {missing_columns}" )

    # Parse dates and sort chronologically for time-series feature engineering
    matches_df [ "date" ] = pd.to_datetime ( matches_df [ "date" ], errors = "coerce" )
    matches_df = matches_df.dropna ( subset = [ "date", "home_team", "away_team", "home_score", "away_score" ] )
    matches_df = matches_df.sort_values ( by = "date" ).reset_index ( drop = True )

    available_seasons: List [ Any ] = sorted ( matches_df [ "season" ].unique ( ).tolist ( ) )
    total_matches: int = len ( matches_df )

    return {
        "league": "Liga MX",
        "country": "Mexico",
        "source_file": csv_path,
        "total_historical_matches": total_matches,
        "seasons_count": len ( available_seasons ),
        "seasons_list": available_seasons,
        "dataframe": matches_df
    }