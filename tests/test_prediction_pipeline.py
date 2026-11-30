import pandas as pd
from backend.services.build_database import normalize_team_name, derive_match_result
from backend.services.feature_builder import MatchFeatureBuilder
from backend.models.logistic_regression_predictor import LogisticRegressionPredictor, FEATURE_COLUMNS
from backend.agents.analysis_agent import AnalysisAgent


def test_team_name_normalization ( ):
    assert normalize_team_name ( "América" ) == "Club America"
    assert normalize_team_name ( "Querétaro FC" ) == "Queretaro"
    assert normalize_team_name ( "Atlético de San Luis" ) == "Atletico San Luis"
    assert normalize_team_name ( "Toluca" ) == "Deportivo Toluca"


def test_derive_match_result_labels ( ):
    assert derive_match_result ( 3, 1 ) == "H"
    assert derive_match_result ( 1, 1 ) == "D"
    assert derive_match_result ( 0, 2 ) == "A"


def test_leakage_free_feature_builder ( ):
    sample_matches = pd.DataFrame ( [
        {
            "match_id": "1",
            "date": "2022-01-08",
            "season": "2021-2022",
            "round": "1",
            "home_team": "Deportivo Toluca",
            "away_team": "Club America",
            "home_score": 2,
            "away_score": 1,
            "result": "H"
        },
        {
            "match_id": "2",
            "date": "2022-01-15",
            "season": "2021-2022",
            "round": "2",
            "home_team": "Club America",
            "away_team": "Deportivo Toluca",
            "home_score": 1,
            "away_score": 1,
            "result": "D"
        }
    ] )

    builder = MatchFeatureBuilder ( form_window = 5, h2h_window = 5 )
    feature_matrix = builder.build_historical_feature_matrix ( sample_matches )

    assert len ( feature_matrix ) == 2
    # Second match must reflect Toluca's prior victory without peeking at match 2 outcome
    second_row = feature_matrix.iloc [ 1 ]
    assert second_row [ "away_form_pts_5" ] == 3.0
    assert second_row [ "h2h_away_wins" ] == 1.0


def test_logistic_regression_probabilities_sum_to_one ( ):
    # Create synthetic balanced training dataset covering all 3 outcome classes
    rows = [ ]
    labels = [ "H", "D", "A" ] * 12
    for idx, target in enumerate ( labels ):
        row_data = { col: float ( ( idx % 5 ) * 0.2 + 0.1 ) for col in FEATURE_COLUMNS }
        row_data [ "target_result" ] = target
        rows.append ( row_data )

    train_df = pd.DataFrame ( rows )
    predictor = LogisticRegressionPredictor ( artifact_path = "tests/temp_test_model.joblib" )
    predictor.fit ( features_df = train_df, targets = train_df [ "target_result" ] )

    sample_input = { col: 0.5 for col in FEATURE_COLUMNS }
    probs = predictor.predict_match_probabilities ( sample_input )

    assert 0.0 <= probs [ "H" ] <= 1.0
    assert 0.0 <= probs [ "D" ] <= 1.0
    assert 0.0 <= probs [ "A" ] <= 1.0
    assert abs ( ( probs [ "H" ] + probs [ "D" ] + probs [ "A" ] ) - 1.0 ) < 1e-6


def test_confidence_label_thresholds ( ):
    assert AnalysisAgent._compute_confidence_label ( 55.0, 25.0, 20.0 ) == "Alta"
    assert AnalysisAgent._compute_confidence_label ( 44.0, 31.0, 25.0 ) == "Media"
    assert AnalysisAgent._compute_confidence_label ( 36.0, 34.0, 30.0 ) == "Baja"