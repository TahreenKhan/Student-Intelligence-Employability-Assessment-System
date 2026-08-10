# AI-Driven Holistic Student Performance Prediction & Deserving Student Shortlisting System (SIEAS)

[![CI Pipeline](https://github.com/your-org/SIEAS/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/SIEAS/actions)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%20%7C%203.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Transformers%20%26%20Embeddings-FFD21E.svg)](https://huggingface.co/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.1+-EE4C2C.svg)](https://pytorch.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3+-F7931E.svg)](https://scikit-learn.org/)
[![Architecture](https://img.shields.io/badge/Architecture-4--Tier%20Hybrid%20Pipeline-success.svg)](#system-architecture)

> **Official SRS Implementation Blueprint**: A 360-degree student evaluation platform combining standard academic grades, behavioral habits, and **Hugging Face NLP-evaluated practical project competency** to discover deserving students and **Tier-2 "Practical Gems"** traditional mark-centric evaluation overlooks.

---

## 📑 Table of Contents
1. [System Overview & Architecture](#-system-overview--architecture)
2. [Project Directory & File Structure](#-project-directory--file-structure)
3. [Step-by-Step Installation Guide](#-step-by-step-installation-guide)
4. [Git Collaboration & Multi-Developer Branching Workflow](#-git-collaboration--multi-developer-branching-workflow)
5. [Developer 1 Guide: Data Engineering & Synthetic Pipeline](#-developer-1-guide-data-engineering--synthetic-pipeline)
6. [Developer 2 Guide: Core ML, Deep Learning & Hugging Face NLP Engine](#-developer-2-guide-core-ml-deep-learning--hugging-face-nlp-engine)
7. [Developer 3 Guide: Full-Stack FastAPI, UI Dashboard & Intervention Engine](#-developer-3-guide-full-stack-fastapi-ui-dashboard--intervention-engine)
8. [Quality Gates & Verification Testing](#-quality-gates--verification-testing)
9. [Glossary & Troubleshooting Guide](#-glossary--troubleshooting-guide)

---

## 🏗️ System Overview & Architecture

Traditional evaluation only counts written exam marks and GPA, failing practical problem solvers. This system unifies 4 decoupled tiers:

```mermaid
graph TD
    subgraph Tier1["Tier 1: Data Ingestion & Engineering (Dev 1)"]
        Raw["Multi-Format Data (Excel, CSV, PDF Resumes, JSON)"] --> Ingestion["ingestion.py"]
        Ingestion --> Preprocess["preprocessing.py (Median / KNN Imputer)"]
        Preprocess --> FeatureEng["feature_engineering.py (Ratios & Taxonomy)"]
        FeatureEng --> CTGAN["synthetic_generator.py (CTGAN / SMOTE)"]
        CTGAN --> Store[("data/processed/ (Parquet & CSV)")]
    end

    subgraph Tier2["Tier 2: AI / ML / NLP Modeling Engine (Dev 2)"]
        Store --> MiniLM["nlp_engine.py (MiniLM 384-d Embeddings)"]
        Store --> TabularML["train_ml.py (9 Tabular ML Suite)"]
        Store --> DeepLearn["train_dl.py (ANN, 1D-CNN, LSTM, GRU)"]
        MiniLM --> DSSIEngine["dssi_engine.py (35/35/15/15 DSSI & Tiers)"]
        TabularML --> DSSIEngine
        DeepLearn --> DSSIEngine
        DSSIEngine --> XAIEngine["xai_engine.py (SHAP & LIME Attributions)"]
        DSSIEngine --> Eval["evaluate_models.py (14-Model Benchmarker)"]
    end

    subgraph Tier3["Tier 3: API & Recommendation Backend (Dev 3)"]
        XAIEngine --> FastAPI["main.py (FastAPI Microservice)"]
        Eval --> FastAPI
        FastAPI --> RecEngine["recommendation_engine.py (Intervention Matrix)"]
        FastAPI --> PDFGen["pdf_exporter.py (Student Performance Cards)"]
    end

    subgraph Tier4["Tier 4: Interactive Web UI Dashboard (Dev 3)"]
        FastAPI --> Dashboard["dashboard/ (index.html, style.css, app.js)"]
        Dashboard --> LeaderboardView["Deserving Student Leaderboard"]
        Dashboard --> PredictorView["Live 360° AI Evaluator"]
        Dashboard --> BenchmarkView["14-Model Comparison Hub"]
        Dashboard --> XAIView["SHAP Force Plot & Action Checklist"]
    end
```

---

## 📁 Project Directory & File Structure

```
SIEAS/
│
├── .github/
│   └── workflows/
│       └── ci.yml                 # Automated CI test runner for all PRs and branches
│
├── Docs/
│   └── srs.md                     # Full Software Requirements Specification document
│
├── data/
│   ├── raw/                       # Place raw files: data (1).xlsx, CSVs, PDF resumes (.gitkeep)
│   ├── processed/                 # Unified feature store (processed_features.parquet, feature_matrix.csv)
│   └── synthetic/                 # CTGAN / SMOTE generated synthetic datasets
│
├── models/
│   └── checkpoints/               # Saved model weights (.joblib, .pt, scalers) (.gitkeep)
│
├── src/
│   ├── __init__.py
│   │
│   ├── data/                      # ─── DEVELOPER 1 DOMAIN ───
│   │   ├── __init__.py
│   │   ├── ingestion.py           # Multi-format data loader (.xlsx multi-header, .csv, PDF resume text)
│   │   ├── preprocessing.py       # Median/KNN imputer, StandardScaler, OneHotEncoder, SHA-256 anonymization
│   │   ├── feature_engineering.py # Study_to_Gaming_Ratio, Burnout_Risk, DSC/AEC/SEC/VEC/INP averages
│   │   └── synthetic_generator.py # CTGAN & SMOTE synthetic generator balancing practical profiles
│   │
│   ├── models/                    # ─── DEVELOPER 2 DOMAIN ───
│   │   ├── __init__.py
│   │   ├── nlp_engine.py          # Hugging Face MiniLM (384-d) project complexity grader (0-100)
│   │   ├── train_ml.py            # 9 ML Models: XGBoost, LightGBM, RF, SVM, KNN, NB, LR, DT
│   │   ├── train_dl.py            # Deep Learning: ANN, 1D-CNN (sequence), LSTM, BiLSTM, GRU
│   │   ├── dssi_engine.py         # Deserving Student Shortlist Index (35/35/15/15) + Tier Allocator
│   │   └── evaluate_models.py     # 14-Model Benchmarker (Accuracy, F1, Precision, Recall, Latency)
│   │
│   ├── explainability/            # ─── DEVELOPER 2 DOMAIN ───
│   │   ├── __init__.py
│   │   └── xai_engine.py          # SHAP force plot values & LIME textual attribution engine
│   │
│   ├── engine/                    # ─── DEVELOPER 3 DOMAIN ───
│   │   ├── __init__.py
│   │   └── recommendation_engine.py # Course Risk Classifier & Personalized Action Plan Matrix
│   │
│   ├── utils/                     # ─── DEVELOPER 3 DOMAIN ───
│   │   ├── __init__.py
│   │   └── pdf_exporter.py        # Official downloadable PDF report card generator
│   │
│   └── api/                       # ─── DEVELOPER 3 DOMAIN ───
│       ├── __init__.py
│       └── main.py                # FastAPI microservice exposing REST endpoints & dashboard static mount
│
├── dashboard/                     # ─── DEVELOPER 3 DOMAIN ───
│   ├── index.html                 # Interactive dashboard UI (Leaderboard, Predictor, Model Hub, XAI)
│   ├── style.css                  # Modern responsive styling & glassmorphism theme
│   └── app.js                     # Chart.js visualizations, FastAPI API client, dynamic table rendering
│
├── tests/                         # ─── QUALITY GATES (ALL DEVS) ───
│   ├── __init__.py
│   ├── test_data_pipeline.py      # Gate 1: Developer 1 Tests
│   ├── test_models.py             # Gate 2: Developer 2 NLP & Model Tests
│   ├── test_xai_engine.py         # Gate 3: Developer 2 XAI Tests
│   └── test_api_endpoints.py      # Gate 4: Developer 3 API Tests
│
├── .gitignore                     # Ignores large binaries, venvs, caches, temporary datasets
├── requirements.txt               # Complete pinned dependency list
└── README.md                      # Comprehensive project guide & developer manual
```

---

## ⚙️ Step-by-Step Installation Guide

Follow these instructions to set up your local development environment.

### 1. System Prerequisites
- **Python**: Version `3.10` or `3.11` (Recommended). Check with:
  ```bash
  python --version
  ```
- **Git**: Installed and configured on your machine. Check with:
  ```bash
  git --version
  ```

### 2. Clone the Repository
```bash
git clone https://github.com/your-org/SIEAS.git
cd SIEAS
```

### 3. Create & Activate Virtual Environment

#### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
> *If you see an execution policy warning in PowerShell, run:* `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

#### On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Verify Installation
Run the automated test suite to ensure all dependencies and modules are functional:
```bash
pytest
```
*You should see all quality gate tests passing!*

### 6. Quick Start & Execution Shortcuts

You can launch any tier or workflow using standard `npm` or `python` commands:

| Task / Subsystem | Command | Description |
| :--- | :--- | :--- |
| **Start Live Web App & API** | `npm run dev`<br>*or* `python -m uvicorn src.api.main:app --reload` | Launches FastAPI server on `http://127.0.0.1:8000` and opens the Cyberpunk Web Dashboard. |
| **Run Data Pipeline (Tier 1)** | `npm run pipeline`<br>*or* `python run_pipeline.py` | Ingests, preprocesses, engineers features, and synthesizes 1,000 student records into `data/processed/`. |
| **Train All Models (Tier 2)** | `npm run train`<br>*or* `python train_all_models.py` | Trains 9 ML + 5 DL neural nets, scores Hugging Face MiniLM project embeddings, & outputs benchmarks. |
| **Run Dev 2 AI Demo** | `python demo_dev2.py` | Interactive terminal demonstration of Hugging Face NLP scoring, DSSI computation, & SHAP/LIME XAI explanations. |
| **Run Full Test Suite** | `npm test`<br>*or* `pytest -v` | Executes all 21 automated unit, integration, and endpoint tests across 5 quality gates. |

---

## 🤝 Git Collaboration & Multi-Developer Branching Workflow

To ensure smooth collaboration without merge conflicts, all 3 developers will work on dedicated feature branches decoupled by architectural tier.

### 🌳 Branching Strategy Overview
- `main`: **Production Ready Only**. Protected branch. Merged only via approved Pull Requests (PRs).
- `develop`: **Integration Branch**. Staging branch where all features are consolidated and tested.
- `dev-1/data-pipeline`: **Developer 1 Dedicated Branch** (Data engineering, ingestion, preprocessing, synthetic data).
- `dev-2/ml-nlp-engine`: **Developer 2 Dedicated Branch** (NLP transformer, ML/DL models, DSSI formula, SHAP/LIME).
- `dev-3/backend-ui-interventions`: **Developer 3 Dedicated Branch** (FastAPI backend, dashboard UI, recommendation engine, PDF export).

---

### 🔒 STRICT CODE OWNERSHIP & FILE BOUNDARY POLICY (CRITICAL)

> ⚠️ **MANDATORY RULE FOR ALL DEVELOPERS**: 
> **"Every developer must ONLY modify their assigned files. DO NOT edit or modify another developer's files under any circumstances."**
> This policy prevents merge conflicts, preserves modular decoupling, and guarantees that each team member's quality gate is independently verifiable.

#### 🛡️ Developer File Ownership & Boundaries Matrix

| Developer | Branch | 🟢 STRICTLY ALLOWED (Your Files) | 🔴 FORBIDDEN (Do NOT Edit) |
| :--- | :--- | :--- | :--- |
| **Developer 1**<br>*(Data Engineer)* | `dev-1/data-pipeline` | • `src/data/ingestion.py`<br>• `src/data/preprocessing.py`<br>• `src/data/feature_engineering.py`<br>• `src/data/synthetic_generator.py`<br>• `tests/test_data_pipeline.py`<br>• `data/` directory | ❌ `src/models/*`<br>❌ `src/explainability/*`<br>❌ `src/api/*`<br>❌ `src/engine/*`<br>❌ `dashboard/*`<br>❌ `tests/test_models.py`<br>❌ `tests/test_api_endpoints.py` |
| **Developer 2**<br>*(ML / DL / NLP Lead)* | `dev-2/ml-nlp-engine` | • `src/models/nlp_engine.py`<br>• `src/models/train_ml.py`<br>• `src/models/train_dl.py`<br>• `src/models/dssi_engine.py`<br>• `src/models/evaluate_models.py`<br>• `src/explainability/xai_engine.py`<br>• `tests/test_models.py`<br>• `tests/test_xai_engine.py`<br>• `models/checkpoints/` | ❌ `src/data/*`<br>❌ `src/api/*`<br>❌ `src/engine/*`<br>❌ `src/utils/*`<br>❌ `dashboard/*`<br>❌ `tests/test_data_pipeline.py`<br>❌ `tests/test_api_endpoints.py` |
| **Developer 3**<br>*(Backend API & UI)* | `dev-3/backend-ui-interventions` | • `src/api/main.py`<br>• `src/engine/recommendation_engine.py`<br>• `src/utils/pdf_exporter.py`<br>• `dashboard/index.html`<br>• `dashboard/style.css`<br>• `dashboard/app.js`<br>• `tests/test_api_endpoints.py` | ❌ `src/data/*`<br>❌ `src/models/*`<br>❌ `src/explainability/*`<br>❌ `tests/test_data_pipeline.py`<br>❌ `tests/test_models.py`<br>❌ `tests/test_xai_engine.py` |

#### 🚫 Pull Request (PR) Rejection Criteria:
1. If a PR from `dev-1/data-pipeline` modifies files in `src/models/`, `src/api/`, or `dashboard/`, the PR will be **immediately rejected**.
2. If a PR from `dev-2/ml-nlp-engine` modifies files in `src/data/`, `src/api/`, or `dashboard/`, the PR will be **immediately rejected**.
3. If a PR from `dev-3/backend-ui-interventions` modifies files in `src/data/` or `src/models/`, the PR will be **immediately rejected**.
4. GitHub automatically enforces this via `.github/CODEOWNERS`.

---

```mermaid
gitGraph
   commit id: "Initial Scaffolding"
   branch develop
   checkout develop
   commit id: "Setup Integrations"
   branch dev-1/data-pipeline
   branch dev-2/ml-nlp-engine
   branch dev-3/backend-ui-interventions
   checkout dev-1/data-pipeline
   commit id: "feat: ETL & Feature Engineering"
   checkout dev-2/ml-nlp-engine
   commit id: "feat: HF MiniLM & DSSI Engine"
   checkout dev-3/backend-ui-interventions
   commit id: "feat: FastAPI & Dashboard UI"
   checkout develop
   merge dev-1/data-pipeline id: "Merge Gate 1"
   merge dev-2/ml-nlp-engine id: "Merge Gate 2 & 3"
   merge dev-3/backend-ui-interventions id: "Merge Gate 4 & 5"
   checkout main
   merge develop id: "Release v1.3.0" tag: "v1.3.0"
```

### 📋 Step-by-Step Developer Collaboration Guide

#### Step 1: Switch to Your Assigned Branch
Before writing code, create and switch to your feature branch:

- **Developer 1**:
  ```bash
  git checkout -b dev-1/data-pipeline
  ```
- **Developer 2**:
  ```bash
  git checkout -b dev-2/ml-nlp-engine
  ```
- **Developer 3**:
  ```bash
  git checkout -b dev-3/backend-ui-interventions
  ```

#### Step 2: Keep Your Branch Synchronized with `develop`
Before starting work each morning, pull the latest changes from `develop`:
```bash
git fetch origin
git pull origin develop
```

#### Step 3: Staging and Committing Changes
Use **Conventional Commits** for clear version logs:
- `feat:` New feature implementation
- `fix:` Bug fix
- `test:` Adding or modifying unit tests
- `docs:` Documentation updates

Example:
```bash
git status
git add src/data/ingestion.py tests/test_data_pipeline.py
git commit -m "feat(data): implement multi-header excel parser and schema validation"
```

#### Step 4: Pushing Your Branch to Remote
```bash
git push -u origin dev-1/data-pipeline
```

#### Step 5: Opening a Pull Request (PR)
1. Go to your repository on GitHub.
2. Click **"Compare & pull request"**.
3. Set base branch: `develop` $\leftarrow$ compare branch: `dev-1/data-pipeline`.
4. Ensure your PR description lists the Functional Requirement (FR) IDs fulfilled.
5. Verify that the GitHub Actions CI passes all tests automatically.
6. Request review from at least one teammate before merging into `develop`.

---

## 🛠️ Developer 1 Guide: Data Engineering & Synthetic Pipeline

### 👤 Role: Data Engineer & Synthetic Pipeline Architect
- **Branch**: `dev-1/data-pipeline`
- **Assigned Files**:
  - `src/data/ingestion.py`
  - `src/data/preprocessing.py`
  - `src/data/feature_engineering.py`
  - `src/data/synthetic_generator.py`
  - `tests/test_data_pipeline.py`

---

### 📌 Developer 1 Tasks & Step-by-Step Logic

#### Task 1.1: Multi-Format Data Ingestion (`src/data/ingestion.py`)
- **What to do**: Read raw `.xlsx` (with multi-level headers `[0, 1, 2, 3]`), `.csv`, `.json`, and extract text from student PDF resumes.
- **Key Functions**:
  - `load_student_data(file_path)`: Detects extension and loads into `pandas.DataFrame`.
  - `extract_pdf_resume_text(pdf_path)`: Uses `pypdf` or `pdfplumber` to extract resume text for Developer 2's NLP engine.
  - `validate_schema(df)`: Verifies all 113 demographic, academic, and behavioral columns exist.

#### Task 1.2: Data Cleaning & Preprocessing (`src/data/preprocessing.py`)
- **What to do**:
  1. Fill missing behavioral times (`Study_time`, `Gaming_Time`) with **Median Imputation** (`SimpleImputer`).
  2. Fill missing marks with **KNNImputer** ($k=5$).
  3. One-hot encode categorical features (`Gender`, `Region`, `Fjob`, `Mjob`).
  4. Anonymize student names & roll IDs using **SHA-256 hashing** for privacy compliance (NFR-03).

#### Task 1.3: Feature Engineering & Ratios (`src/data/feature_engineering.py`)
- **Calculations to implement**:
  $$\text{Study\_to\_Gaming\_Ratio} = \frac{\text{Study\_time}}{\text{Gaming\_Time} + 0.1}$$
  $$\text{Burnout\_Risk} = \begin{cases} 1 & \text{if } \text{Travel\_time} > 3 \text{ and } \text{Sleep Duration} < 6 \\ 0 & \text{otherwise} \end{cases}$$
- **Course Taxonomy Aggregation**:
  - Group subjects into 5 syllabus categories and calculate average percentages:
    - **`DSC_Avg`**: Core engineering (OS, Data Structures, DBMS, Software Testing).
    - **`AEC_Avg`**: Ability enhancement (Applied Math, Basic Electrical, C/Java).
    - **`SEC_Avg`**: Skill enhancement (Web Page Design, OOP, UI Design).
    - **`VEC_Avg`**: Value education (Environmental Studies, Ethics, Yoga).
    - **`INP_Avg`**: Industry internship & capstone project marks.

#### Task 1.4: Synthetic Data Generation (`src/data/synthetic_generator.py`)
- **What to do**: Generate 1000+ synthetic student rows using **CTGAN** (`CTGANSynthesizer`) or **SMOTE** to balance the dataset (especially underrepresented high-practical/low-academic profiles).
- **Final Output Files**:
  - `data/processed/processed_features.parquet`
  - `data/processed/feature_matrix.csv`

### 🧪 How Developer 1 Tests & Verifies (Gate 1)
Run the automated data pipeline test suite:
```bash
pytest tests/test_data_pipeline.py -v
```
*Gate 1 Threshold: 100% schema match, zero null values, 1000+ synthetic rows generated.*

---

## 🧠 Developer 2 Guide: Core ML, Deep Learning & Hugging Face NLP Engine

### 👤 Role: ML/DL & NLP Modeling Lead
- **Branch**: `dev-2/ml-nlp-engine`
- **Assigned Files**:
  - `src/models/nlp_engine.py`
  - `src/models/train_ml.py`
  - `src/models/train_dl.py`
  - `src/models/dssi_engine.py`
  - `src/models/evaluate_models.py`
  - `src/explainability/xai_engine.py`
  - `tests/test_models.py`
  - `tests/test_xai_engine.py`

---

### 📌 Developer 2 Tasks & Step-by-Step Logic

#### Task 2.1: Hugging Face NLP Scoring Engine (`src/models/nlp_engine.py`)
- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **What to do**:
  1. Load pre-trained MiniLM transformer.
  2. Pass student project writeup & resume summary to generate a **384-dimensional dense vector embedding**.
  3. Predict project complexity score ($S_{proj} \in [0, 100]$) and categorize into:
     - `Low` ($< 50$)
     - `Medium` ($50 - 69$)
     - `High` ($70 - 84$)
     - `Exceptional` ($\ge 85$)

#### Task 2.2: Tabular ML Suite & Deep Learning Models (`train_ml.py` & `train_dl.py`)
Train and benchmark **14 Models**:
1. **9 Tabular ML Models**:
   - Logistic Regression, Linear Regression, Random Forest, XGBoost, LightGBM, SVM, Naïve Bayes, Decision Tree, KNN.
2. **5 Deep Learning Neural Networks**:
   - **ANN**: Multi-layer dense neural network.
   - **1D-CNN**: 1D Convolutional network scanning across semester mark sequences.
   - **RNN / LSTM / BiLSTM / GRU**: Recurrent neural networks modeling semester-over-semester progression (Sem 1 to Sem 6).
- **Split & Checkpointing**:
  - 80% Training / 20% Testing split.
  - Save best models (`.joblib` or `.pt`) to `models/checkpoints/`.

#### Task 2.3: DSSI Calculator Engine (`src/models/dssi_engine.py`)
Implement the core mathematical formula ($S_{DSSI} \in [0, 100]$):
$$S_{DSSI} = 0.35 \times S_{acad} + 0.35 \times S_{proj} + 0.15 \times S_{intern} + 0.15 \times S_{extra}$$

**Student Tier Assignment Logic**:
```python
if proj_score >= 75.0 and acad_score < 65.0:
    tier = "Tier-2: Practical Gem (Shortlist Alert!)"  # Core project value!
elif proj_score >= 75.0 and acad_score >= 75.0:
    tier = "Tier-1: Deserving Star Talent"
elif acad_score >= 75.0:
    tier = "Tier-3: Consistent Academic"
else:
    tier = "Tier-4: Needs Support"
```

#### Task 2.4: Explainable AI Engine (`src/explainability/xai_engine.py`)
- **SHAP (SHapley Additive exPlanations)**: Generate feature attribution force plot data (positive/negative contributors).
- **LIME (Local Interpretable Model-agnostic Explanations)**: Generate human-readable plain text rules explaining predictions.
- **Output**: Clean JSON dictionary for Developer 3's API & frontend.

#### Task 2.5: Model Benchmarker (`src/models/evaluate_models.py`)
- Calculate Accuracy, Precision, Recall, Weighted F1-Score, MAE, and RMSE.
- Output benchmark JSON payload ensuring **NFR-02 target ($F1 \ge 0.88$) is satisfied**.

### 🧪 How Developer 2 Tests & Verifies (Gates 2 & 3)
```bash
# Run model training & evaluation
python src/models/evaluate_models.py

# Run unit tests for NLP, DSSI, and XAI
pytest tests/test_models.py tests/test_xai_engine.py -v
```
*Gate 2 & 3 Thresholds: RF/XGBoost F1 > 0.88, Embedding dimension = 384, Valid SHAP JSON payload.*

---

## 🌐 Developer 3 Guide: Full-Stack FastAPI, UI Dashboard & Intervention Engine

### 👤 Role: Backend API, UI Dashboard & Intervention Lead
- **Branch**: `dev-3/backend-ui-interventions`
- **Assigned Files**:
  - `src/api/main.py`
  - `src/engine/recommendation_engine.py`
  - `src/utils/pdf_exporter.py`
  - `dashboard/index.html`
  - `dashboard/style.css`
  - `dashboard/app.js`
  - `tests/test_api_endpoints.py`

---

### 📌 Developer 3 Tasks & Step-by-Step Logic

#### Task 3.1: FastAPI REST Microservice Layer (`src/api/main.py`)
Expose high-performance async REST API endpoints:

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health status & readiness check |
| `POST` | `/api/v1/data/upload` | Upload batch Excel/CSV student records |
| `POST` | `/api/v1/predict/single` | Real-time 360° inference for 1 student profile |
| `GET` | `/api/v1/shortlist/deserving` | Retrieve ranked DSSI leaderboard (Tier-1 & Tier-2) |
| `GET` | `/api/v1/explain/{roll_id}` | Retrieve SHAP force plot values & LIME attributions |
| `GET` | `/api/v1/models/benchmark` | Retrieve comparative metrics for all 14 models |
| `GET` | `/api/v1/report/{roll_id}/pdf` | Download official PDF performance report card |

#### Task 3.2: Personalized Recommendation Engine (`src/engine/recommendation_engine.py`)
Implement the diagnostic decision matrix from SRS Section 8:
- If **SEC < 50%** (Skill deficiency) $\rightarrow$ Suggest *"AWS / Cloud Certification"* and *"Hands-on GitHub Workshop"*.
- If **AEC < 50%** (Ability deficiency) $\rightarrow$ Suggest *"Remedial Math & Logic Bootcamp"*.
- If **DSC < 50%** (Core theory deficiency) $\rightarrow$ Suggest *"Faculty Office Hours"* and *"Peer Mentoring"*.
- If **VEC < 50%** (Value deficiency) $\rightarrow$ Suggest *"Ethics & Social Responsibility Seminar"*.
- If **Project Score < 50%** (Practical deficiency) $\rightarrow$ Suggest *"Pair with Industry Mentor & Open-Source Templates"*.

#### Task 3.3: Interactive Web UI Dashboard (`dashboard/`)
Build a modern, responsive web application (accessible at `http://127.0.0.1:8000/dashboard/index.html`):
1. **Deserving Student Leaderboard**: Table sorted by DSSI, featuring special glowing badges for **Tier-2 "💎 Practical Gems"** and **Tier-1 "🌟 Deserving Stars"**.
2. **Live AI Holistic Predictor**: Interactive input form to evaluate single students in real-time.
3. **14-Model Comparison Hub**: Interactive Chart.js bar graphs comparing all 14 ML/DL/NLP models.
4. **Individual Student XAI Card**: Interactive SHAP horizontal bar attribution chart + downloadable PDF report card.

#### Task 3.4: PDF Exporter (`src/utils/pdf_exporter.py`)
- Produce clean, professional PDF report cards with student ID, category mark breakdown, DSSI composite score, tier badge, and prioritized action plan checklist.

### 🧪 How Developer 3 Tests & Runs the App (Gate 4 & 5)
```bash
# 1. Start the FastAPI Server with live reload
uvicorn src.api.main:app --reload --port 8000

# 2. Run API integration unit tests
pytest tests/test_api_endpoints.py -v
```
- Open your browser at: **`http://127.0.0.1:8000/dashboard/index.html`**
- Interactive Swagger API docs: **`http://127.0.0.1:8000/docs`**

*Gate 4 & 5 Thresholds: HTTP 200 responses, single-prediction latency < 1.5s, interactive UI dashboard rendering.*

---

## 🎯 Quality Gates & Verification Testing

To guarantee production readiness, all developers must pass their respective Verification Gates:

| Gate | Scope | Verification Command | Success Threshold | Owner |
| :--- | :--- | :--- | :--- | :--- |
| **Gate 1** | Data pipeline & GAN generation | `pytest tests/test_data_pipeline.py` | 100% schema match, zero nulls, 1000+ synthetic rows | Dev 1 |
| **Gate 2** | HF Embeddings & Model Training | `python src/models/evaluate_models.py` | RF/XGBoost F1 > 0.88, Embedding Dim = 384 | Dev 2 |
| **Gate 3** | SHAP & LIME XAI Generation | `pytest tests/test_xai_engine.py` | Valid SHAP JSON payload generated for any row | Dev 2 |
| **Gate 4** | FastAPI Routes & Security | `pytest tests/test_api_endpoints.py` | HTTP 200, latency < 1.5s for prediction | Dev 3 |
| **Gate 5** | End-to-End Web Dashboard | Open `http://127.0.0.1:8000/dashboard/` | Full live leaderboard & instant prediction | Dev 3 |

To run the complete test suite at once:
```bash
pytest --cov=src --cov-report=term-missing tests/
```

---

## 📖 Glossary & Troubleshooting Guide

### Key Concepts
- **DSSI (Deserving Student Shortlist Index)**: The core composite score (0–100) that balances 35% academics with 65% practical project, internship, and extra-curricular performance.
- **Tier-2 Practical Gem**: A student with high practical competence ($\ge 75\%$) but moderate/low written exam marks ($< 65\%$). Our system highlights these students to prevent them from being overlooked.
- **SHAP (SHapley Additive exPlanations)**: Mathematical credit attribution explaining how each feature shifted a student's score from the base average.
- **Sentence-Transformers (MiniLM)**: Pre-trained NLP transformer converting natural language project writeups into 384-dimensional dense vectors.

### Common Troubleshooting Tips
1. **`ModuleNotFoundError: No module named 'src'`**:
   - Ensure you are running commands from the root `SIEAS/` directory where `src/` is located.
   - Set `PYTHONPATH=.` or run with `python -m pytest`.
2. **PyTorch / SentenceTransformer Download Delay**:
   - On first run, Hugging Face downloads `sentence-transformers/all-MiniLM-L6-v2` (~80MB). A built-in lightweight fallback embedder runs automatically if offline.
3. **PowerShell Script Activation Error**:
   - Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in PowerShell to enable the virtual environment.

---

## 📜 License
Developed for educational research and holistic student shortlisting. Distributed under the MIT License.
