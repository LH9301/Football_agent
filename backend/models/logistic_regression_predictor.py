import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression


# Fixed ordered feature schema matching MatchFeatureBuilder output (22 numerical features)
FEATURE_COLUMNS: List [ str ] = [
    "home_hist_win_rate",
    "home_hist_gf_avg",
    "home_hist_ga_avg",
    "home_form_pts_5",
    "home_form_gf_5",
    "home_form_ga_5",
    "home_venue_win_rate",
    "home_venue_gf_avg",
    "home_venue_ga_avg",
    "away_hist_win_rate",
    "away_hist_gf_avg",
    "away_hist_ga_avg",
    "away_form_pts_5",
    "away_form_gf_5",
    "away_form_ga_5",
    "away_venue_win_rate",
    "away_venue_gf_avg",
    "away_venue_ga_avg",
    "h2h_home_wins",
    "h2h_draws",
    "h2h_away_wins",
    "h2h_goal_diff"
]

CLASS_LABELS: List [ str ] = [ "H", "D", "A" ]


class LogisticRegressionPredictor:
    """Multinomial Logistic Regression predictor for Home (H), Draw (D), and Away (A) probabilities."""

    def __init__ (
        self,
        artifact_path: str = "backend/models/artifacts/multinomial_logreg_v1.joblib",
        regularization_c: float = 0.5,
        load_existing: bool = True
    ) -> None:
        self.artifact_path: str = artifact_path
        self.regularization_c: float = regularization_c
        self.pipeline: Optional [ Pipeline ] = None

        # Only load artifact if it exists and is non-empty (> 0 bytes)
        if load_existing and os.path.exists ( self.artifact_path ) and os.path.getsize ( self.artifact_path ) > 0:
            self.load_model ( )

    def build_pipeline ( self ) -> Pipeline:
        # Standardize features before fitting L2-regularized Multinomial Logistic Regression
        return Pipeline ( steps = [
            ( "scaler", StandardScaler ( ) ),
            (
                "classifier",
                LogisticRegression (
                    solver = "lbfgs",
                    C = self.regularization_c,
                    max_iter = 1000,
                    random_state = 42
                )
            )
        ] )

    def fit ( self, features_df: pd.DataFrame, targets: pd.Series ) -> None:
        X_train: pd.DataFrame = features_df [ FEATURE_COLUMNS ].copy ( )
        y_train: pd.Series = targets.copy ( )

        self.pipeline = self.build_pipeline ( )
        self.pipeline.fit ( X_train, y_train )

    def save_model ( self ) -> None:
        if self.pipeline is None:
            raise RuntimeError ( "Cannot save an untrained LogisticRegressionPredictor." )
        os.makedirs ( os.path.dirname ( self.artifact_path ), exist_ok = True )
        joblib.dump ( self.pipeline, self.artifact_path )

    def load_model ( self ) -> None:
        if not os.path.exists ( self.artifact_path ) or os.path.getsize ( self.artifact_path ) == 0:
            raise FileNotFoundError ( f"Valid trained model artifact not found at: {self.artifact_path}" )
        self.pipeline = joblib.load ( self.artifact_path )

    def predict_proba_matrix ( self, features_df: pd.DataFrame ) -> np.ndarray:
        if self.pipeline is None:
            raise RuntimeError ( "Model pipeline is not loaded or trained." )
        X_eval: pd.DataFrame = features_df [ FEATURE_COLUMNS ].copy ( )
        raw_probs: np.ndarray = self.pipeline.predict_proba ( X_eval )
        model_classes: List [ str ] = list ( self.pipeline.named_steps [ "classifier" ].classes_ )

        # Reorder columns strictly to [H, D, A]
        ordered_indices: List [ int ] = [ model_classes.index ( label ) for label in CLASS_LABELS ]
        return raw_probs [ :, ordered_indices ]

    def predict_match_probabilities ( self, feature_dict: Dict [ str, float ] ) -> Dict [ str, float ]:
        if self.pipeline is None:
            raise RuntimeError ( "Model pipeline is not loaded or trained." )

        # Construct single-row DataFrame preserving exact training column order
        row_values: Dict [ str, List [ float ] ] = {
            col: [ float ( feature_dict.get ( col, 0.0 ) ) ] for col in FEATURE_COLUMNS
        }
        single_df: pd.DataFrame = pd.DataFrame ( row_values )
        probs_row: np.ndarray = self.predict_proba_matrix ( single_df ) [ 0 ]

        return {
            "H": float ( probs_row [ 0 ] ),
            "D": float ( probs_row [ 1 ] ),
            "A": float ( probs_row [ 2 ] )
        }

    def get_feature_weights_summary ( self ) -> Dict [ str, Dict [ str, float ] ]:
        if self.pipeline is None:
            raise RuntimeError ( "Model pipeline is not loaded or trained." )

        classifier: LogisticRegression = self.pipeline.named_steps [ "classifier" ]
        model_classes: List [ str ] = list ( classifier.classes_ )
        weights_by_class: Dict [ str, Dict [ str, float ] ] = { }

        for label in CLASS_LABELS:
            class_idx: int = model_classes.index ( label )
            coefs: np.ndarray = classifier.coef_ [ class_idx ]
            weights_by_class [ label ] = {
                FEATURE_COLUMNS [ i ]: round ( float ( coefs [ i ] ), 4 )
                for i in range ( len ( FEATURE_COLUMNS ) )
            }

        return weights_by_class