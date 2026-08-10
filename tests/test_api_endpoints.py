"""
Gate 4 Verification Tests: FastAPI Endpoints & Security
"""

import os
import sys
from starlette.testclient import TestClient

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.api.main import (
    app,
    SingleStudentPredictRequest,
    predict_single_student,
)

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    print("[PASS] test_health_endpoint")


def test_shortlist_deserving_endpoint():
    response = client.get("/api/v1/shortlist/deserving")
    assert response.status_code == 200
    data = response.json()
    assert "leaderboard" in data
    assert data["total_students"] >= 1
    print("[PASS] test_shortlist_deserving_endpoint")


def test_single_student_prediction_endpoint():
    payload = SingleStudentPredictRequest(
        roll_id="TEST_STU_01",
        name="Integration Test Student",
        dsc_core_score=60.0,
        sec_skill_score=90.0,
        aec_ability_score=65.0,
        vec_value_score=75.0,
        internship_score=80.0,
        extracurricular_score=70.0,
        project_description="Built a scalable microservices architecture using FastAPI, Docker, and Redis.",
        github_url="https://github.com/test/repo",
        study_time=3.0,
        gaming_time=1.0,
        travel_time=1.0,
        sleep_duration=7.0
    )
    res = predict_single_student(payload)
    assert "dssi_score" in res
    assert "tier" in res
    assert "recommendations" in res
    assert "xai_explanation" in res
    print("[PASS] test_single_student_prediction_endpoint")


def test_models_benchmark_endpoint():
    response = client.get("/api/v1/models/benchmark")
    assert response.status_code == 200
    data = response.json()
    assert len(data["models"]) >= 14
    assert data["overall_f1_target_met"] is False
    assert "NOT MET" in data["nfr_02_status"]
    print("[PASS] test_models_benchmark_endpoint")


def test_upload_batch_file_endpoint():
    dummy_csv_content = b"Name of Student,Roll ID,DSC_Avg,SEC_Avg,AEC_Avg,VEC_Avg\nStudent A,STU001,80,90,70,60\nStudent B,STU002,65,75,80,85\n"
    response = client.post(
        "/api/v1/data/upload",
        files={"file": ("test_batch.csv", dummy_csv_content, "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["records_ingested"] >= 1
    print("[PASS] test_upload_batch_file_endpoint")


def test_explain_endpoint():
    shortlist_res = client.get("/api/v1/shortlist/deserving").json()
    first_roll = shortlist_res["leaderboard"][0]["roll_id"]
    response = client.get(f"/api/v1/explain/{first_roll}")
    assert response.status_code == 200
    data = response.json()
    assert "shap_features" in data
    assert "base_value" in data
    print("[PASS] test_explain_endpoint")


def test_pdf_report_endpoint():
    shortlist_res = client.get("/api/v1/shortlist/deserving").json()
    first_roll = shortlist_res["leaderboard"][0]["roll_id"]
    response = client.get(f"/api/v1/report/{first_roll}/pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert len(response.content) > 0
    print("[PASS] test_pdf_report_endpoint")


def test_uploaded_files_tracking_and_deletion_endpoint():
    # 1. Upload dummy file
    dummy_csv_content = b"Name of Student,Roll ID,DSC_Avg,SEC_Avg\nFileTrack Student A,FT001,85,95\n"
    up_res = client.post(
        "/api/v1/data/upload",
        files={"file": ("track_test.csv", dummy_csv_content, "text/csv")}
    )
    assert up_res.status_code == 200
    up_data = up_res.json()
    file_id = up_data["file_id"]
    assert file_id.startswith("file_")

    # 2. Verify file appears in GET /api/v1/data/files
    files_res = client.get("/api/v1/data/files")
    assert files_res.status_code == 200
    files_data = files_res.json()
    assert any(f["file_id"] == file_id for f in files_data["files"])

    # 3. Delete specific file via DELETE /api/v1/data/files/{file_id}
    del_res = client.delete(f"/api/v1/data/files/{file_id}")
    assert del_res.status_code == 200
    del_data = del_res.json()
    assert del_data["status"] == "success"
    assert del_data["deleted_file_id"] == file_id

    # 4. Verify file is removed from registry
    files_res_after = client.get("/api/v1/data/files").json()
    assert not any(f["file_id"] == file_id for f in files_res_after["files"])
    print("[PASS] test_uploaded_files_tracking_and_deletion_endpoint")


def test_clear_data_endpoint():
    response = client.delete("/api/v1/data/clear")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    print("[PASS] test_clear_data_endpoint")



if __name__ == "__main__":
    print("Running Gate 4 API Tests...")
    test_health_endpoint()
    test_shortlist_deserving_endpoint()
    test_single_student_prediction_endpoint()
    test_models_benchmark_endpoint()
    test_upload_batch_file_endpoint()
    test_uploaded_files_tracking_and_deletion_endpoint()
    test_explain_endpoint()
    test_pdf_report_endpoint()
    print("All Gate 4 tests passed successfully!")

