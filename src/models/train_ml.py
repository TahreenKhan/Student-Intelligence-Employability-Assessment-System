"""
Module: src/models/train_ml.py
Task 2.2: Tabular Machine Learning Models Suite (Developer 2)

Trains and benchmarks 9 Machine Learning baseline & tree models:
1. Logistic Regression (LR)
2. Linear Regression (Continuous prediction)
3. Random Forest (RF)
4. XGBoost (XGB)
5. LightGBM (LGBM)
6. Support Vector Machine (SVM)
7. Naïve Bayes (NB)
8. Decision Tree (DT)
9. K-Nearest Neighbors (KNN)

Saves best model checkpoints (.joblib) to models/checkpoints/.
"""

import os
import logging
from typing import Dict, Any, Tuple, Optional
import joblib
import numpy as np
import pandas as pd

# Prevent joblib/loky subprocess warning on Windows
os.environ["LOKY_MAX_CPU_COUNT"] = str(os.cpu_count() or 4)

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, r2_score

try:
    import xgboost as xgb  # type: ignore # pyrefly: ignore [missing-import]
except ImportError:
    xgb = None

try:
    import lightgbm as lgb  # type: ignore # pyrefly: ignore [missing-import]
except ImportError:
    lgb = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def prepare_model_dataset(
    df: pd.DataFrame,
    target_col: str = "Academic_Risk_Label"
) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Extract numerical feature matrix X and target series y from Developer 1's dataset.
    Excludes non-numeric identity columns (Roll ID, Enrollment No., Name of Student, Batch, etc.),
    derived target summary scores (Practical_Score, Academic_Score, DSSI_Score),
    and course category averages (DSC_Avg_Core, AEC_Avg_Ability, VEC_Avg_Values, etc.)
    from X to eliminate target leakage.
    Requires Academic_Risk_Label as target column; raises ValueError if missing.
    """
    df_clean = df.copy()

    # 1. Identify and extract target y
    if target_col in df_clean.columns:
        y = df_clean[target_col].round().astype(int)
    else:
        raise ValueError(
            f"Required supervised-learning target '{target_col}' is missing from dataset."
        )

    # 2. Columns to exclude from numerical model feature input X to prevent target & component leakage
    leakage_and_id_cols = [
        "Roll ID", "Enrollment No.", "Name of Student", "Batch",
        "Name", "Roll_ID", "Enrollment_No", "Student_Name",
        "DSSI_Score", "Target_Tier", "tier", "tier_label",
        "Practical_Score", "Academic_Score", "Academic_Risk_Label",
        "DSC_Avg_Core", "AEC_Avg_Ability", "VEC_Avg_Values", "SEC_Avg_Practical", "INP_Avg_Internship",
        "DSC_Avg", "AEC_Avg", "SEC_Avg", "VEC_Avg", "INP_Avg"
    ]

    subj_keywords = [
        "OSY", "STE", "DSU", "DMS", "DCC", "MIC", "BSC", "CGR", "BLP", "DTE", "EGP",
        "AMS", "BEE", "PIC", "JPR", "BMS", "ENG", "ENDS", "SPI", "CLS",
        "WPD", "OOP", "UID", "PWP", "PCO", "WPC", "ICT",
        "EES", "YAM", "SFS", "EIC",
        "IPR", "Capstone", "Internship", "Project",
        "Total", "out of", "Result", "Sem-1", "Sem-2", "Sem-3", "Sem-4", "Sem-5", "Sem-6",
        "S1-", "S2-", "S3-", "S4-", "S5-", "S6-", "TH-", "PR-", "SLA-", "OR-", "TW-", "SW-"
    ]

    # Exclude non-numeric columns, target/ID/leakage columns, and raw subject marks
    drop_cols = [
        c for c in df_clean.columns
        if c in leakage_and_id_cols
        or any(kw.lower() in str(c).lower() for kw in subj_keywords)
        or not pd.api.types.is_numeric_dtype(df_clean[c])
    ]
    X = df_clean.drop(columns=drop_cols, errors="ignore")

    logger.info(f"Prepared un-leaked model dataset: X shape {X.shape}, y shape {y.shape}")
    return X, y


class TabularMLSuite:
    def __init__(self, checkpoints_dir: str = "models/checkpoints"):
        self.checkpoints_dir = checkpoints_dir
        os.makedirs(self.checkpoints_dir, exist_ok=True)
        self.models: Dict[str, Any] = {}
        self.benchmark_results: Dict[str, Dict[str, float]] = {}

    def initialize_models(self):
        """Instantiate ML tabular algorithms."""
        self.models["RandomForest"] = RandomForestClassifier(n_estimators=100, random_state=42)
        self.models["LogisticRegression"] = LogisticRegression(max_iter=1000, random_state=42)
        self.models["DecisionTree"] = DecisionTreeClassifier(max_depth=5, random_state=42)
        self.models["SVM"] = SVC(probability=True, random_state=42)
        self.models["NaiveBayes"] = GaussianNB()
        self.models["KNN"] = KNeighborsClassifier(n_neighbors=9, metric="cosine")

        self.models["LinearRegression"] = LinearRegression()

        if xgb is not None:
            self.models["XGBoost"] = xgb.XGBClassifier(eval_metric="logloss", random_state=42)
        if lgb is not None:
            self.models["LightGBM"] = lgb.LGBMClassifier(random_state=42, verbose=-1)

    def train_and_evaluate(
        self,
        X: pd.DataFrame,
        y: Optional[pd.Series] = None,
        test_size: float = 0.2
    ) -> Dict[str, Dict[str, float]]:
        """
        Split dataset 80/20, train each model, calculate metrics, and save checkpoints.
        Splits real student records first so X_test contains 100% real hold-out student data.
        """
        if y is None or any(not pd.api.types.is_numeric_dtype(X[c]) for c in X.columns):
            # Check if Roll ID exists to partition real vs synthetic rows
            if "Roll ID" in X.columns:
                is_synth = X["Roll ID"].astype(str).str.startswith("SYNTH_")
                df_real = X[~is_synth].copy()
                df_synth = X[is_synth].copy()

                X_real, y_real = prepare_model_dataset(df_real)
                X_synth, y_synth = prepare_model_dataset(df_synth)

                X_train_real, X_test, y_train_real, y_test = train_test_split(
                    X_real, y_real, test_size=test_size, random_state=42
                )
                X_train = pd.concat([X_train_real, X_synth], axis=0)
                y_train = pd.concat([y_train_real, y_synth], axis=0)
            else:
                X_mat, y_vec = prepare_model_dataset(X)
                X_train, X_test, y_train, y_test = train_test_split(
                    X_mat, y_vec, test_size=test_size, random_state=42
                )
        else:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )

        self.initialize_models()
        for name, model in self.models.items():
            try:
                logger.info(f"Training ML Model: {name}...")
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)

                if name == "LinearRegression":
                    # Continuous evaluation metrics
                    r2 = float(r2_score(y_test, y_pred))
                    acc = max(0.0, min(1.0, float(r2)))
                    f1 = float(acc)
                    prec = float(acc)
                    rec = float(acc)
                else:
                    acc = float(accuracy_score(y_test, y_pred))
                    f1 = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
                    prec = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
                    rec = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))

                self.benchmark_results[name] = {
                    "accuracy": round(acc, 4),
                    "f1_score": round(f1, 4),
                    "precision": round(prec, 4),
                    "recall": round(rec, 4)
                }

                # Save checkpoint
                save_path = os.path.join(self.checkpoints_dir, f"{name.lower()}_model.joblib")
                joblib.dump(model, save_path)
                logger.info(f"{name} trained - F1/Acc: {f1:.4f} | Saved: {save_path}")

            except Exception as e:
                logger.error(f"Error training {name}: {e}")

        return self.benchmark_results

    def load_model(self, model_name: str) -> Any:
        """
        Load a trained model checkpoint by name from disk.
        """
        save_path = os.path.join(self.checkpoints_dir, f"{model_name.lower()}_model.joblib")
        if os.path.exists(save_path):
            return joblib.load(save_path)
        else:
            logger.warning(f"Checkpoint for {model_name} not found at {save_path}.")
            return None

