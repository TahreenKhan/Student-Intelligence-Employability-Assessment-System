import os
import sys
import json
import pandas as pd
import numpy as np

sys.path.insert(0, ".")

from src.models.train_ml import TabularMLSuite, prepare_model_dataset
from src.models.train_dl import DeepLearningSuite
from src.models.evaluate_models import benchmark_all_models

print("=========================================================")
print("SIEAS MODEL TRAINING PIPELINE - DATASET: data (1).xlsx")
print("=========================================================")

parquet_path = "data/processed/processed_features.parquet"
df = pd.read_parquet(parquet_path)
print(f"Loaded processed dataset shape: {df.shape}")

# 1. Prepare un-leaked feature matrix X and target y
X, y = prepare_model_dataset(df)
print(f"Feature matrix X shape: {X.shape}")
print(f"Target y shape       : {y.shape}")
print(f"Target distribution  :\n{y.value_counts()}")

# 2. Train Tabular ML Suite (9 Models)
print("\n--- Training Tabular ML Suite (RandomForest, XGBoost, LightGBM, SVM, KNN, NB, LR, DT, LinearRegression) ---")
ml_suite = TabularMLSuite(checkpoints_dir="models/checkpoints")
ml_results = ml_suite.train_and_evaluate(df)

print("\nModel Training Results & Evaluation Metrics:")
for m_name, m_metrics in ml_results.items():
    print(f"  * {m_name:<20}: Accuracy={m_metrics['accuracy']:.4f} | F1-Score={m_metrics['f1_score']:.4f} | Precision={m_metrics['precision']:.4f} | Recall={m_metrics['recall']:.4f}")

# 3. Train Deep Learning Suite (ANN, 1D-CNN, LSTM)
print("\n--- Training Deep Learning Neural Network Suite (ANN, 1D-CNN, LSTM/GRU) ---")
dl_suite = DeepLearningSuite(checkpoints_dir="models/checkpoints")
res_ann = dl_suite.train_ann(X.values, y.values)
res_cnn = dl_suite.train_cnn(X.values, y.values)
res_lstm = dl_suite.train_rnn(X.values, y.values, rnn_type="LSTM", bidirectional=True)

print(f"  * ANN Checkpoint   : {res_ann['saved_path']} ({res_ann['status']})")
print(f"  * 1D-CNN Checkpoint: {res_cnn['saved_path']} ({res_cnn['status']})")
print(f"  * LSTM Checkpoint  : {res_lstm['saved_path']} ({res_lstm['status']})")

# 4. Generate & Print Model Benchmark Payload
print("\n--- Generating Overall 14-Model Benchmarks Payload ---")
benchmarks = benchmark_all_models(ml_results)
print(f"Top Performing Model: {benchmarks['top_performing_model']}")
print(f"Overall Target Met  : {benchmarks['overall_f1_target_met']}")
print(f"NFR-02 Compliance   : {benchmarks['nfr_02_status']}")

print("\n=========================================================")
print("ALL MODELS TRAINED AND SAVED TO models/checkpoints/")
print("=========================================================\n")
