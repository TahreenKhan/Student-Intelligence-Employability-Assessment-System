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
from typing import Dict, Any, Tuple
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, r2_score

try:
    import xgboost as xgb
except ImportError:
    xgb = None

try:
    import lightgbm as lgb
except ImportError:
    lgb = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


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
        self.models["KNN"] = KNeighborsClassifier(n_neighbors=5)

        self.models["LinearRegression"] = LinearRegression()

        if xgb is not None:
            self.models["XGBoost"] = xgb.XGBClassifier(eval_metric="logloss", random_state=42)
        if lgb is not None:
            self.models["LightGBM"] = lgb.LGBMClassifier(random_state=42, verbose=-1)

    def train_and_evaluate(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        test_size: float = 0.2
    ) -> Dict[str, Dict[str, float]]:
        """
        Split dataset 80/20, train each model, calculate metrics, and save checkpoints.
        """
        self.initialize_models()
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )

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

