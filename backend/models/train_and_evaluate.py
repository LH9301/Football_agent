import os
import json
import sqlite3
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from sklearn.metrics import accuracy_score, log_loss
from backend.services.feature_builder import MatchFeatureBuilder
from backend.models.logistic_regression_predictor import (
    LogisticRegressionPredictor,
    CLASS_LABELS
)


def compute_multiclass_brier_score ( y_true_labels: List [ str ], prob_matrix: np.ndarray ) -> float:
    # Convert categorical labels ('H', 'D', 'A') into one-hot indicator matrix
    n_samples: int = len ( y_true_labels )
    one_hot: np.ndarray = np.zeros ( ( n_samples, len ( CLASS_LABELS ) ), dtype = float )

    for idx, label in enumerate ( y_true_labels ):
        class_pos: int = CLASS_LABELS.index ( label )
        one_hot [ idx, class_pos ] = 1.0

    squared_errors: np.ndarray = np.sum ( ( prob_matrix - one_hot ) ** 2, axis = 1 )
    return float ( np.mean ( squared_errors ) )


def run_training_and_evaluation (
    sqlite_db_path: str = "database/liga_mx.db",
    artifact_path: str = "backend/models/artifacts/multinomial_logreg_v1.joblib",
    report_path: str = "docs/model_evaluation_report.json",
    warmup_matches: int = 30,
    train_ratio: float = 0.80
) -> Dict [ str, Any ]:
    if not os.path.exists ( sqlite_db_path ):
        raise FileNotFoundError ( f"SQLite database not found at: {sqlite_db_path}. Run build_database.py first." )

    # 1. Load clean historical matches ordered chronologically
    connection = sqlite3.connect ( sqlite_db_path )
    matches_df: pd.DataFrame = pd.read_sql_query ( "SELECT * FROM matches ORDER BY date ASC", connection )
    connection.close ( )

    # 2. Generate leakage-free feature matrix across all historical matches
    feature_builder: MatchFeatureBuilder = MatchFeatureBuilder ( form_window = 5, h2h_window = 5 )
    full_feature_df: pd.DataFrame = feature_builder.build_historical_feature_matrix ( matches_df )

    # Discard early warm-up matches where teams lack historical window depth
    modeling_df: pd.DataFrame = full_feature_df.iloc [ warmup_matches: ].reset_index ( drop = True )

    # 3. Chronological 80/20 Train-Test Split (past -> future)
    split_index: int = int ( len ( modeling_df ) * train_ratio )
    train_df: pd.DataFrame = modeling_df.iloc [ :split_index ].reset_index ( drop = True )
    test_df: pd.DataFrame = modeling_df.iloc [ split_index: ].reset_index ( drop = True )

    # 4. Fit Multinomial Logistic Regression on training split
    predictor: LogisticRegressionPredictor = LogisticRegressionPredictor (
        artifact_path = artifact_path,
        regularization_c = 0.5,
        load_existing = False
    )
    predictor.fit ( features_df = train_df, targets = train_df [ "target_result" ] )

    # 5. Evaluate on out-of-sample future test split
    test_probs: np.ndarray = predictor.predict_proba_matrix ( test_df )
    y_test_true: List [ str ] = test_df [ "target_result" ].tolist ( )
    y_test_pred: List [ str ] = [
        CLASS_LABELS [ int ( np.argmax ( row ) ) ] for row in test_probs
    ]

    # Align probability columns lexicographically ['A', 'D', 'H'] as required by scikit-learn log_loss
    lex_labels: List [ str ] = sorted ( CLASS_LABELS )
    lex_indices: List [ int ] = [ CLASS_LABELS.index ( label ) for label in lex_labels ]
    test_probs_lex: np.ndarray = test_probs [ :, lex_indices ]

    acc_value: float = float ( accuracy_score ( y_test_true, y_test_pred ) )
    logloss_value: float = float ( log_loss ( y_test_true, test_probs_lex, labels = lex_labels ) )
    brier_value: float = compute_multiclass_brier_score ( y_test_true, test_probs )

    # Baseline comparison (uniform 33.3% random predictor)
    uniform_probs: np.ndarray = np.full_like ( test_probs, 1.0 / 3.0 )
    baseline_logloss: float = float ( log_loss ( y_test_true, uniform_probs [ :, lex_indices ], labels = lex_labels ) )
    baseline_brier: float = compute_multiclass_brier_score ( y_test_true, uniform_probs )

    # 6. Retrain on 100% of available historical data before saving production artifact
    predictor.fit ( features_df = modeling_df, targets = modeling_df [ "target_result" ] )
    predictor.save_model ( )

    evaluation_report: Dict [ str, Any ] = {
        "model_name": "Multinomial Logistic Regression (L2 regularized, Softmax)",
        "artifact_saved_at": artifact_path,
        "dataset_summary": {
            "total_matches_in_db": len ( matches_df ),
            "warmup_discarded": warmup_matches,
            "modeling_samples": len ( modeling_df ),
            "train_samples": len ( train_df ),
            "test_samples": len ( test_df ),
            "train_date_range": f"{train_df [ 'date' ].min ( )} to {train_df [ 'date' ].max ( )}",
            "test_date_range": f"{test_df [ 'date' ].min ( )} to {test_df [ 'date' ].max ( )}"
        },
        "test_metrics": {
            "accuracy": round ( acc_value, 4 ),
            "log_loss": round ( logloss_value, 4 ),
            "multiclass_brier_score": round ( brier_value, 4 )
        },
        "uniform_baseline_comparison": {
            "baseline_log_loss": round ( baseline_logloss, 4 ),
            "baseline_brier_score": round ( baseline_brier, 4 )
        },
        "learned_coefficients_sample": predictor.get_feature_weights_summary ( )
    }

    os.makedirs ( os.path.dirname ( report_path ), exist_ok = True )
    with open ( report_path, "w", encoding = "utf-8" ) as report_file:
        json.dump ( evaluation_report, report_file, indent = 2, ensure_ascii = False )

    print ( json.dumps ( evaluation_report [ "test_metrics" ], indent = 2 ) )
    return evaluation_report


if __name__ == "__main__":
    run_training_and_evaluation ( )