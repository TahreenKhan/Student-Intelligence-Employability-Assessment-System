"""
Module: src/api/main.py
Task 3.1: FastAPI REST Microservice Layer (Developer 3)

Exposes REST endpoints connecting the data pipeline, NLP/ML models,
XAI engine, and recommendation engine to the Web UI dashboard.
"""

import os
import tempfile
import logging
import pandas as pd
from typing import Dict, Any, List, Optional

try:
    from fastapi import FastAPI, File, UploadFile, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import Response, RedirectResponse
    from fastapi.staticfiles import StaticFiles
    from pydantic import BaseModel, Field
except (ImportError, ModuleNotFoundError):
    from starlette.applications import Starlette
    from starlette.exceptions import HTTPException  # type: ignore
    from starlette.middleware.cors import CORSMiddleware  # type: ignore
    from starlette.responses import Response, RedirectResponse  # type: ignore
    from starlette.staticfiles import StaticFiles  # type: ignore

    class FastAPI(Starlette):  # type: ignore
        def __init__(self, title: str = "", version: str = "", description: str = "", **kwargs):
            super().__init__(**kwargs)


    class BaseModel:  # type: ignore
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)
        def model_dump(self):
            return self.__dict__
        def dict(self):
            return self.__dict__

    def Field(default=None, **kwargs):  # type: ignore
        return default

    def File(*args, **kwargs):  # type: ignore
        return None

    class UploadFile:  # type: ignore
        filename: str = ""

from src.models.nlp_engine import HuggingFaceNLPEngine
from src.models.dssi_engine import compute_dssi
from src.models.evaluate_models import benchmark_all_models
from src.explainability.xai_engine import ExplainableAIEngine
from src.engine.recommendation_engine import PersonalizedInterventionEngine
from src.utils.pdf_exporter import generate_student_pdf_report

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# FastAPI Application
app = FastAPI(
    title="AI-Driven Holistic Student Performance & Shortlisting API",
    version="1.3.0",
    description="Backend microservice for student risk detection, NLP project scoring, DSSI ranking, and XAI."
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
nlp_engine = HuggingFaceNLPEngine()
xai_engine = ExplainableAIEngine()
intervention_engine = PersonalizedInterventionEngine(critical_threshold=50.0, moderate_threshold=70.0)

from src.data.ingestion import load_student_data
from src.data.preprocessing import clean_and_preprocess_data
from src.data.feature_engineering import compute_engineered_features



def load_initial_student_database() -> List[Dict[str, Any]]:
    """
    Load real 207-student dataset from data/raw/data (1).xlsx if present,
    run feature engineering, compute DSSI scores, and populate database.
    """
    excel_path = os.path.join("data", "raw", "data (1).xlsx")
    if os.path.exists(excel_path):
        try:
            logger.info(f"Loading real student dataset from {excel_path}...")
            raw_df = load_student_data(excel_path)
            preprocessed_df = clean_and_preprocess_data(raw_df, anonymize=False)
            fe_df = compute_engineered_features(preprocessed_df)

            db = []
            for idx, row in fe_df.iterrows():
                roll_id = str(row.get("Roll ID", f"STU{idx+101}"))
                name = str(row.get("Name of Student", f"Student {idx+1}"))
                dsc = float(row.get("DSC_Avg", 65.0))
                sec = float(row.get("SEC_Avg", 70.0))
                aec = float(row.get("AEC_Avg", 60.0))
                vec = float(row.get("VEC_Avg", 70.0))
                inp = float(row.get("INP_Avg", 70.0))

                proj = round((sec * 0.6) + (inp * 0.4), 2)
                intern = round(inp, 2)
                extra = round((sec * 0.5) + (vec * 0.5), 2)
                acad = round((0.4 * dsc) + (0.3 * aec) + (0.3 * vec), 2)

                dssi_res = compute_dssi(
                    acad_score=acad,
                    proj_score=proj,
                    intern_score=intern,
                    extra_score=extra
                )

                db.append({
                    "roll_id": roll_id,
                    "name": name,
                    "acad_score": round(acad, 2),
                    "proj_score": round(proj, 2),
                    "intern_score": round(intern, 2),
                    "extra_score": round(extra, 2),
                    "dssi_score": dssi_res["dssi_score"],
                    "tier": dssi_res["tier"],
                    "tier_label": dssi_res["tier_label"],
                    "badge": dssi_res["badge"],
                    "project_title": f"Applied Engineering Project ({roll_id})",
                    "github_url": f"https://github.com/student/{roll_id.lower()}",
                    "scores": {"DSC_Avg": round(dsc, 2), "SEC_Avg": round(sec, 2), "AEC_Avg": round(aec, 2), "VEC_Avg": round(vec, 2), "Project_Score": round(proj, 2)}
                })
            logger.info(f"Successfully loaded {len(db)} real student records into STUDENT_DATABASE.")
            return db
        except Exception as e:
            logger.warning(f"Could not parse raw excel dataset ({e}). Using seed database.")

    return [
        {
            "roll_id": "STU101",
            "name": "Aarav Sharma",
            "acad_score": 62.0,
            "proj_score": 92.0,
            "intern_score": 85.0,
            "extra_score": 80.0,
            "dssi_score": 78.65,
            "tier": "Tier-2",
            "tier_label": "Practical Gem (Shortlist Alert!)",
            "badge": "💎 Practical Gem",
            "project_title": "Distributed Task Queue & Kubernetes Microservices",
            "github_url": "https://github.com/aarav/dist-queue",
            "scores": {"DSC_Avg": 58.0, "SEC_Avg": 88.0, "AEC_Avg": 64.0, "VEC_Avg": 70.0, "Project_Score": 92.0}
        },
        {
            "roll_id": "STU102",
            "name": "Priya Patel",
            "acad_score": 88.0,
            "proj_score": 90.0,
            "intern_score": 90.0,
            "extra_score": 85.0,
            "dssi_score": 88.55,
            "tier": "Tier-1",
            "tier_label": "Deserving Star Talent",
            "badge": "🌟 Deserving Star",
            "project_title": "Transformer-Based Biomedical Named Entity Recognition",
            "github_url": "https://github.com/priya/bio-ner",
            "scores": {"DSC_Avg": 89.0, "SEC_Avg": 92.0, "AEC_Avg": 85.0, "VEC_Avg": 82.0, "Project_Score": 90.0}
        },
        {
            "roll_id": "STU103",
            "name": "Rohan Verma",
            "acad_score": 82.0,
            "proj_score": 45.0,
            "intern_score": 40.0,
            "extra_score": 50.0,
            "dssi_score": 57.95,
            "tier": "Tier-3",
            "tier_label": "Consistent Academic",
            "badge": "📚 Academic Star",
            "project_title": "Basic Portfolio Website",
            "github_url": "https://github.com/rohan/portfolio",
            "scores": {"DSC_Avg": 84.0, "SEC_Avg": 45.0, "AEC_Avg": 80.0, "VEC_Avg": 78.0, "Project_Score": 45.0}
        },
        {
            "roll_id": "STU104",
            "name": "Ananya Singh",
            "acad_score": 48.0,
            "proj_score": 40.0,
            "intern_score": 30.0,
            "extra_score": 40.0,
            "dssi_score": 41.30,
            "tier": "Tier-4",
            "tier_label": "Needs Support",
            "badge": "🛠️ Needs Support",
            "project_title": "Simple Calculator App",
            "github_url": "https://github.com/ananya/calculator",
            "scores": {"DSC_Avg": 45.0, "SEC_Avg": 48.0, "AEC_Avg": 42.0, "VEC_Avg": 55.0, "Project_Score": 40.0}
        }
    ]


STUDENT_DATABASE: List[Dict[str, Any]] = load_initial_student_database()

# Tag initial database records with file_id
for _s in STUDENT_DATABASE:
    if "file_id" not in _s:
        _s["file_id"] = "initial_seed"
    if "record_id" not in _s:
        _s["record_id"] = f"initial_{_s['roll_id']}"

UPLOADED_FILES: List[Dict[str, Any]] = [{
    "file_id": "initial_seed",
    "filename": "data (1).xlsx (Initial)",
    "upload_time": "Initial Boot",
    "record_count": len(STUDENT_DATABASE),
    "roll_ids": [_s["roll_id"] for _s in STUDENT_DATABASE]
}] if len(STUDENT_DATABASE) > 0 else []


# Pydantic Request Models
class SingleStudentPredictRequest(BaseModel):
    roll_id: str = Field(default="STU999", description="Unique roll number or student ID")
    name: str = Field(default="Demo Student", description="Full name of student")
    dsc_core_score: float = Field(default=65.0, ge=0.0, le=100.0)
    sec_skill_score: float = Field(default=85.0, ge=0.0, le=100.0)
    aec_ability_score: float = Field(default=60.0, ge=0.0, le=100.0)
    vec_value_score: float = Field(default=75.0, ge=0.0, le=100.0)
    internship_score: float = Field(default=70.0, ge=0.0, le=100.0)
    extracurricular_score: float = Field(default=65.0, ge=0.0, le=100.0)
    project_description: str = Field(
        default="Built a full-stack FastAPI and React real-time chat application with Redis pub/sub and Docker containerization."
    )
    github_url: str = Field(default="https://github.com/student/chat-app")
    study_time: float = Field(default=3.5, ge=0.0)
    gaming_time: float = Field(default=1.5, ge=0.0)
    travel_time: float = Field(default=1.0, ge=0.0)
    sleep_duration: float = Field(default=7.0, ge=0.0)


@app.get("/")
def root_redirect() -> RedirectResponse:
    """Redirect root path to interactive dashboard interface."""
    return RedirectResponse(url="/dashboard/index.html")


@app.get("/health")
def health_check() -> Dict[str, Any]:
    """Health check endpoint confirming API service and dataset status."""
    return {
        "status": "ok",
        "service": "SIEAS Analytics Platform API",
        "version": "1.0.0",
        "students_loaded": len(STUDENT_DATABASE),
        "uploaded_files_tracked": len(UPLOADED_FILES),
        "timestamp": pd.Timestamp.now().isoformat()
    }


def _find_col_val(row, candidates, default=70.0):
    for col in row.index:
        col_str = str(col).strip().lower()
        for cand in candidates:
            if cand in col_str:
                val = row[col]
                if pd.notnull(val):
                    try:
                        v = float(val)
                        return v * 10.0 if v <= 10.0 else v
                    except:
                        pass
    return default

def _find_col_str(row, candidates, default=""):
    for col in row.index:
        col_str = str(col).strip().lower()
        for cand in candidates:
            if cand in col_str:
                val = row[col]
                if pd.notnull(val):
                    return str(val).strip()
    return default


@app.post("/api/v1/data/upload")
async def upload_batch_file(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Ingest a batch Excel or CSV dataset file into the student database.
    Integrates Dev 1 ingestion & feature engineering pipeline.
    """
    global STUDENT_DATABASE, UPLOADED_FILES

    if not file.filename or not file.filename.endswith((".xlsx", ".xls", ".csv")):
        raise HTTPException(status_code=400, detail="Invalid file format. Upload .xlsx or .csv")

    try:
        content = await file.read()
        ext = ".xlsx" if file.filename.endswith((".xlsx", ".xls")) else ".csv"
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        file_id = f"file_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S_%f')[:18]}"
        file_roll_ids: List[str] = []

        try:
            raw_df = load_student_data(tmp_path)
            preprocessed_df = clean_and_preprocess_data(raw_df, anonymize=False)
            fe_df = compute_engineered_features(preprocessed_df)

            ingested_count = 0
            for idx, row in fe_df.iterrows():
                # Extract Roll ID & Name cleanly
                roll_id = str(row.get("Roll ID", row.get("Enrollment No.", _find_col_str(row, ["roll", "id", "enrollment", "number"], f"STU{idx+101}")))).strip()
                if roll_id == "nan" or not roll_id:
                    roll_id = f"STU{idx+101}"

                name = str(row.get("Name of Student", row.get("Name", _find_col_str(row, ["name", "student"], f"Student {idx+1}")))).strip()
                if name == "nan" or not name:
                    name = f"Student {idx+1}"

                dsc = float(row.get("DSC_Avg", _find_col_val(row, ["dsc", "core", "theory", "acad", "marks", "cgpa"], 70.0)))
                sec = float(row.get("SEC_Avg", _find_col_val(row, ["sec", "skill", "practical", "proj"], 75.0)))
                aec = float(row.get("AEC_Avg", _find_col_val(row, ["aec", "ability", "math", "logic"], 65.0)))
                vec = float(row.get("VEC_Avg", _find_col_val(row, ["vec", "value", "extra"], 70.0)))
                inp = float(row.get("INP_Avg", _find_col_val(row, ["inp", "intern"], 70.0)))

                proj = _find_col_val(row, ["proj_score", "project_score", "project"], round((sec * 0.6) + (inp * 0.4), 2))
                intern = _find_col_val(row, ["intern_score", "internship"], round(inp, 2))
                extra = _find_col_val(row, ["extra_score", "extracurricular"], round((sec * 0.5) + (vec * 0.5), 2))
                acad = round((0.4 * dsc) + (0.3 * aec) + (0.3 * vec), 2)

                dssi_res = compute_dssi(acad_score=acad, proj_score=proj, intern_score=intern, extra_score=extra)

                student_record = {
                    "record_id": f"{file_id}_{roll_id}",
                    "roll_id": roll_id,
                    "name": name,
                    "acad_score": round(acad, 2),
                    "proj_score": round(proj, 2),
                    "intern_score": round(intern, 2),
                    "extra_score": round(extra, 2),
                    "dssi_score": dssi_res["dssi_score"],
                    "tier": dssi_res["tier"],
                    "tier_label": dssi_res["tier_label"],
                    "badge": dssi_res["badge"],
                    "project_title": _find_col_str(row, ["project_title", "title", "project"], f"Applied Engineering Project ({roll_id})"),
                    "github_url": _find_col_str(row, ["github", "url", "repo"], f"https://github.com/student/{roll_id.lower()}"),
                    "scores": {"DSC_Avg": round(dsc, 2), "SEC_Avg": round(sec, 2), "AEC_Avg": round(aec, 2), "VEC_Avg": round(vec, 2), "Project_Score": round(proj, 2)},
                    "file_id": file_id,
                    "source_file": file.filename
                }

                # Always append to STUDENT_DATABASE tagged with file_id
                STUDENT_DATABASE.append(student_record)
                file_roll_ids.append(roll_id)
                ingested_count += 1

            record_count = len(fe_df)
            UPLOADED_FILES.append({
                "file_id": file_id,
                "filename": file.filename,
                "upload_time": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                "record_count": ingested_count,
                "roll_ids": file_roll_ids
            })

            return {
                "status": "success",
                "message": f"Successfully ingested {ingested_count} student records from '{file.filename}'. Total Database: {len(STUDENT_DATABASE)} students.",
                "file_id": file_id,
                "records_ingested": ingested_count,
                "total_students": len(STUDENT_DATABASE)
            }
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    except Exception as e:
        logger.error(f"Error processing uploaded batch file: {e}")
        return {
            "status": "error",
            "message": f"Error parsing uploaded file: {str(e)}"
        }


@app.get("/api/v1/data/files")
def get_uploaded_files() -> Dict[str, Any]:
    """Return list of tracked uploaded batch dataset files."""
    return {
        "total_files": len(UPLOADED_FILES),
        "files": UPLOADED_FILES
    }


@app.delete("/api/v1/data/files/{file_id}")
def delete_uploaded_file(file_id: str) -> Dict[str, Any]:
    """Delete a specific uploaded batch file and remove all student records associated with it."""
    global STUDENT_DATABASE, UPLOADED_FILES
    file_entry = next((f for f in UPLOADED_FILES if f["file_id"] == file_id), None)
    if not file_entry:
        raise HTTPException(status_code=404, detail=f"Uploaded file with ID '{file_id}' not found")

    roll_ids_to_remove = set(file_entry.get("roll_ids", []))
    initial_count = len(STUDENT_DATABASE)

    if file_id == "initial_seed":
        STUDENT_DATABASE = [
            s for s in STUDENT_DATABASE
            if s.get("file_id") not in (None, "initial_seed", "") and s.get("roll_id") not in roll_ids_to_remove
        ]
    else:
        STUDENT_DATABASE = [
            s for s in STUDENT_DATABASE
            if s.get("file_id") != file_id
        ]

    removed_count = initial_count - len(STUDENT_DATABASE)
    UPLOADED_FILES = [f for f in UPLOADED_FILES if f["file_id"] != file_id]

    return {
        "status": "success",
        "message": f"Successfully removed uploaded file '{file_entry.get('filename')}' and deleted its {removed_count} student records.",
        "deleted_file_id": file_id,
        "removed_records": removed_count,
        "remaining_students": len(STUDENT_DATABASE)
    }


@app.delete("/api/v1/data/clear")
def clear_student_database() -> Dict[str, Any]:
    """
    Clear all records from the current in-memory student dataset.
    """
    global STUDENT_DATABASE, UPLOADED_FILES
    cleared_count = len(STUDENT_DATABASE)
    STUDENT_DATABASE = []
    UPLOADED_FILES = []
    logger.info(f"Cleared {cleared_count} student records from database.")
    return {
        "status": "success",
        "cleared_records": cleared_count,
        "message": f"Successfully cleared {cleared_count} student records from the database."
    }




@app.post("/api/v1/predict/single")
def predict_single_student(req: SingleStudentPredictRequest) -> Dict[str, Any]:
    """
    Real-time inference for a single student:
    1. Grader project using Hugging Face NLP embedding
    2. Computes composite DSSI score & student tier
    3. Generates SHAP explanation payload
    4. Produces personalized intervention checklist
    """
    # 1. Hugging Face NLP Project Scoring
    nlp_result = nlp_engine.score_project_description(req.project_description, req.github_url)
    proj_score = nlp_result["project_score"]

    # 2. Composite Academic Score (SRS Formula: 0.4*DSC + 0.3*AEC + 0.3*VEC)
    acad_score = round((0.4 * req.dsc_core_score) + (0.3 * req.aec_ability_score) + (0.3 * req.vec_value_score), 2)

    # 3. Compute DSSI
    dssi_result = compute_dssi(
        acad_score=acad_score,
        proj_score=proj_score,
        intern_score=req.internship_score,
        extra_score=req.extracurricular_score
    )

    # 4. Feature map for SHAP
    features = {
        "Project_Complexity_NLP": proj_score,
        "SEC_Avg_Practical": req.sec_skill_score,
        "DSC_Avg_Core": req.dsc_core_score,
        "Study_to_Gaming_Ratio": req.study_time / (req.gaming_time + 0.1),
        "INP_Avg_Internship": req.internship_score,
        "AEC_Avg_Ability": req.aec_ability_score,
        "VEC_Avg_Values": req.vec_value_score,
        "Burnout_Risk": 1.0 if (req.travel_time > 3 and req.sleep_duration < 6) else 0.0
    }
    xai_result = xai_engine.generate_shap_explanation(features)

    # 5. Recommendation Engine
    grades_dict = {
        "SEC_Avg": req.sec_skill_score,
        "AEC_Avg": req.aec_ability_score,
        "DSC_Avg": req.dsc_core_score,
        "VEC_Avg": req.vec_value_score,
        "Project_Score": proj_score
    }
    recs = intervention_engine.generate_recommendations(
        grades_dict,
        student_name=req.name,
        tier=dssi_result["tier"],
        tier_label=dssi_result["tier_label"]
    )

    student_response = {
        "roll_id": req.roll_id,
        "name": req.name,
        "dssi_score": dssi_result["dssi_score"],
        "tier": dssi_result["tier"],
        "tier_label": dssi_result["tier_label"],
        "badge": dssi_result["badge"],
        "dssi_breakdown": dssi_result["breakdown"],
        "nlp_analysis": nlp_result,
        "xai_explanation": xai_result,
        "recommendations": recs,
        "scores": grades_dict
    }

    STUDENT_DATABASE.append(student_response)
    return student_response


@app.get("/api/v1/shortlist/deserving")
def get_shortlisted_students() -> Dict[str, Any]:
    """Return ranked leaderboard prioritizing Tier-1, Tier-2, Tier-3, and Tier-4 students."""
    sorted_students = sorted(STUDENT_DATABASE, key=lambda x: x["dssi_score"], reverse=True)
    return {
        "total_students": len(sorted_students),
        "tier_1_count": sum(1 for s in sorted_students if s.get("tier") == "Tier-1"),
        "tier_2_count": sum(1 for s in sorted_students if s.get("tier") == "Tier-2"),
        "tier_3_count": sum(1 for s in sorted_students if s.get("tier") == "Tier-3"),
        "tier_4_count": sum(1 for s in sorted_students if s.get("tier") == "Tier-4"),
        "leaderboard": sorted_students
    }


@app.get("/api/v1/explain/{roll_id}")
def get_student_explanation(roll_id: str) -> Dict[str, Any]:
    """Retrieve SHAP & LIME explanation data for a specific student."""
    student = next((s for s in STUDENT_DATABASE if s["roll_id"] == roll_id), None)
    if not student:
        raise HTTPException(status_code=404, detail=f"Student with roll_id '{roll_id}' not found")

    scores = student.get("scores", {"DSC_Avg": 60, "SEC_Avg": 60, "AEC_Avg": 60, "VEC_Avg": 60, "Project_Score": 60})
    features = {
        "Project_Complexity_NLP": scores.get("Project_Score", 60.0),
        "SEC_Avg_Practical": scores.get("SEC_Avg", 60.0),
        "DSC_Avg_Core": scores.get("DSC_Avg", 60.0),
        "Study_to_Gaming_Ratio": 1.5,
        "INP_Avg_Internship": student.get("intern_score", 60.0),
        "AEC_Avg_Ability": scores.get("AEC_Avg", 60.0),
        "VEC_Avg_Values": scores.get("VEC_Avg", 60.0),
        "Burnout_Risk": 0.0
    }
    return xai_engine.generate_shap_explanation(features)


@app.get("/api/v1/models/benchmark")
def get_models_benchmark() -> Dict[str, Any]:
    """Retrieve performance metrics across all 14 ML, DL, and NLP models."""
    return benchmark_all_models()


@app.get("/api/v1/report/{roll_id}/pdf")
def download_pdf_report(roll_id: str) -> Response:
    """Generate and return downloadable PDF performance card."""
    student = next((s for s in STUDENT_DATABASE if s["roll_id"] == roll_id), None)
    if not student:
        raise HTTPException(status_code=404, detail=f"Student with roll_id '{roll_id}' not found")

    recs = intervention_engine.generate_recommendations(
        student.get("scores", {}),
        student.get("name", "Student"),
        tier=student.get("tier", "Tier-4"),
        tier_label=student.get("tier_label", "Needs Support")
    )
    student["action_plan"] = recs.get("action_plan", [])
    pdf_bytes = generate_student_pdf_report(student)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{roll_id}.pdf"}
    )


# Static Dashboard Mount
dashboard_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "dashboard")
if os.path.exists(dashboard_path):
    app.mount("/dashboard", StaticFiles(directory=dashboard_path, html=True), name="dashboard")
elif os.path.exists("dashboard"):
    app.mount("/dashboard", StaticFiles(directory="dashboard", html=True), name="dashboard")
