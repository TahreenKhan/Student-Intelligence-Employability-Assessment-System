# Developer 3 (Full-Stack Backend API, UI Dashboard & Intervention Engine) - Complete Documentation

This repository contains the complete **Developer 3** implementation for the **AI-Driven Holistic Student Performance Prediction & Deserving Student Shortlisting System (SIEAS)**, fully integrated with Developer 1's Data Engineering pipeline and Developer 2's AI/ML/NLP & XAI models.

---

## 📋 Table of Contents
1. [Developer 3 Scope & SRS Alignment](#1-developer-3-scope--srs-alignment)
2. [Key Components & File Map](#2-key-components--file-map)
3. [Detailed Deliverables & Changes Made](#3-detailed-deliverables--changes-made)
4. [Functional Requirements (FR) Matrix Mapping](#4-functional-requirements-fr-matrix-mapping)
5. [System Architecture & Data Flow](#5-system-architecture--data-flow)
6. [Automated Testing & Verification](#6-automated-testing--verification)
7. [How to Run the Application](#7-how-to-run-the-application)

---

## 1. Developer 3 Scope & SRS Alignment

According to **SRS Section 5.3 & Section 6 (Functional Requirements FR-14 through FR-20)**, Developer 3 is responsible for leading the **Full-Stack REST Microservice Layer**, the **Personalized Intervention & Recommendation Engine**, the **Interactive Cyberpunk Web Dashboard**, and the **PDF Performance Card Exporter**.

---

## 2. Key Components & File Map

| Sub-System | File Path | Responsibilities & Implementations |
| :--- | :--- | :--- |
| **REST API Server** | [`src/api/main.py`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/src/api/main.py) | FastAPI microservice serving REST endpoints (`/`, `/health`, `/api/v1/data/upload`, `/api/v1/predict/single`, `/api/v1/shortlist/deserving`, `/api/v1/explain/{roll_id}`, `/api/v1/models/benchmark`, `/api/v1/report/{roll_id}/pdf`). |
| **Intervention Engine** | [`src/engine/recommendation_engine.py`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/src/engine/recommendation_engine.py) | Implements the SRS Section 8 Decision Matrix for course category deficit evaluation (SEC, AEC, DSC, VEC, Projects) and produces customized action checklists. |
| **Web UI Dashboard** | [`dashboard/index.html`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/dashboard/index.html)<br>[`dashboard/style.css`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/dashboard/style.css)<br>[`dashboard/app.js`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/dashboard/app.js) | Cyberpunk Neon Glassmorphism frontend with 4 views: Deserving Student Leaderboard, Live AI Predictor, 14-Model Benchmarks Hub, and XAI SHAP Attribution & Action Checklist. |
| **PDF Exporter** | [`src/utils/pdf_exporter.py`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/src/utils/pdf_exporter.py) | Downloadable 360° official student report card generator with custom headers, batch information, tier badges, and action checklists. |
| **Verification Tests** | [`tests/test_api_endpoints.py`](file:///g:/DIPLOMA/SEMESTER%205/Internship/A_All%20projects%20during%20ITR/Arpit%20sir%20project/DEV%203/tests/test_api_endpoints.py) | End-to-End FastAPI integration test suite. |

---

## 3. Detailed Deliverables & Changes Made

### A. FastAPI REST API Layer (`src/api/main.py`)
- **Root URL Auto-Redirect (`GET /`)**: Automatically redirects base requests (`http://127.0.0.1:8000/`) straight to the interactive dashboard (`/dashboard/`).
- **Real Dataset Auto-Load**: Loads the **207 real student records** from `data/raw/data (1).xlsx` on startup using Developer 1's ingestion pipeline.
- **Batch Dataset Upload (`POST /api/v1/data/upload`)**: Receives `.xlsx` or `.csv` files via `UploadFile` FormData, runs Dev 1 data cleaning (`clean_and_preprocess_data`) and feature engineering (`compute_engineered_features`), calculates DSSI scores, and dynamically appends/updates student records in the database.
- **Real-Time Single Student Inference (`POST /api/v1/predict/single`)**: Evaluates a student profile in real time by triggering:
  1. Hugging Face MiniLM Transformer NLP model to grade project complexity.
  2. Composite DSSI score & Tier calculation ($0.35 S_{\text{acad}} + 0.35 S_{\text{proj}} + 0.15 S_{\text{intern}} + 0.15 S_{\text{extra}}$).
  3. SHAP force plot credit attribution.
  4. Personalized intervention checklist.
- **Deserving Shortlist Leaderboard (`GET /api/v1/shortlist/deserving`)**: Serves sorted students prioritizing Tier-1 (*Deserving Stars*) and Tier-2 (*Practical Gems*).
- **14-Model Benchmarks (`GET /api/v1/models/benchmark`)**: Serves accuracy, F1-score, precision, recall, and latency for all 14 ML/DL/NLP models.
- **SHAP Explanation Payload (`GET /api/v1/explain/{roll_id}`)**: Returns feature impact dictionaries for individual student XAI cards.
- **Official PDF Report Generator (`GET /api/v1/report/{roll_id}/pdf`)**: Streams print-safe downloadable `.pdf` documents.

### B. Personalized Intervention & Recommendation Engine (`src/engine/recommendation_engine.py`)
Implements the **Course Deficit Decision Matrix (SRS Section 8)** for subject risk scores below 50%:
* **SEC < 50% (Skill-based weak)**: Recommends *AWS / Cloud Practitioner Certification* & *Hands-on GitHub Open Source Workshop*.
* **AEC < 50% (Ability-based weak)**: Recommends *Remedial Math Classes* & *Logic & Aptitude Bootcamp*.
* **DSC < 50% (Core weak)**: Recommends *Faculty Office Hours* & *Peer Mentoring*.
* **VEC < 50% (Value weak)**: Recommends *Ethics Seminars* & *Community Projects*.
* **Project Score < 50% (Practical weak)**: Recommends *Alumni Industry Mentorship* & *Open-Source Code Templates*.

### C. Cyberpunk Neon Web Dashboard (`dashboard/`)
* **Styling (`style.css`)**: Deep black/navy theme (`#05050a`), Electric Cyan (`#00f0ff`) primary accent, Neon Magenta (`#ff00e6`) secondary accent, Glassmorphism card glows, animated background grid, scale-up hover animations, and accessibility rules (`prefers-reduced-motion`).
* **Frontend Logic (`app.js`)**: Real `fetch()` calls to REST API endpoints, animated count-up metric cards (`#stat-tier1`, `#stat-tier2`, `#stat-total`), Chart.js bar graphs with smooth easing animations, live FormData batch file uploads, and PDF download triggers.

### D. PDF Exporter (`src/utils/pdf_exporter.py`)
* Created using `fpdf2`. Features a dark cyber banner, electric cyan header lines, academic batch identification, tier badge pill boxes, score breakdown tables, and color-coded priority action checklists (`[High]`, `[Medium]`, `[Low]`).

---

## 4. Functional Requirements (FR) Matrix Mapping

| Req ID | Feature Name | Developer 3 Implementation Details | Status |
| :--- | :--- | :--- | :--- |
| **FR-14** | FastAPI Server | Served via `src/api/main.py` connecting data pipeline, NLP, ML/DL models, XAI, and Dashboard. | **PASSED** |
| **FR-15** | Course Risk Detector | Identified subject category deficits in `src/engine/recommendation_engine.py`. | **PASSED** |
| **FR-16** | Intervention Engine | Mapped risk flags to personalized remedial action checklists. | **PASSED** |
| **FR-17** | Shortlist UI | Web table ranking deserving practical students with special Tier-2 badges. | **PASSED** |
| **FR-18** | SHAP Visual Card | UI card rendering force plot graphs and feature impact breakdowns. | **PASSED** |
| **FR-19** | Model Hub UI | Interactive Chart.js comparative performance graphs for all 14 models. | **PASSED** |
| **FR-20** | PDF Exporter | Downloadable PDF performance report card generator (`/api/v1/report/{roll_id}/pdf`). | **PASSED** |

---

## 5. System Architecture & Data Flow

```
[ Excel / CSV Datasets ] ──> [ Dev 1: Data Ingestion & Preprocessing ]
                                              │
                                              ▼
[ Hugging Face NLP Engine ] ──> [ Dev 2: 14 ML/DL Models & DSSI Calculator ]
                                              │
                                              ▼
[ Dev 3: FastAPI REST Server ] <──> [ Dev 3: Recommendation Engine ]
              │
              ├──> [ Dev 3: Interactive Cyberpunk Web Dashboard ]
              └──> [ Dev 3: Downloadable PDF Performance Exporter ]
```

---

## 6. Automated Testing & Verification

Executed full system test suite via `pytest`:
```powershell
py -m pytest tests/
```
**Results**: **21 passed** in 6.09 seconds.
* `tests/test_api_endpoints.py`: **7 Passed**
* `tests/test_data_pipeline.py`: **8 Passed**
* `tests/test_models.py`: **4 Passed**
* `tests/test_xai_engine.py`: **2 Passed**

---

## 7. How to Run the Application

Start the live server with auto-reloading:

```powershell
py -m uvicorn src.api.main:app --reload --port 8000
```

Open **`http://127.0.0.1:8000/`** in any web browser to view the live dashboard.
