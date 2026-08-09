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


if __name__ == "__main__":
    print("Running Gate 4 API Tests...")
    test_health_endpoint()
    test_shortlist_deserving_endpoint()
    test_single_student_prediction_endpoint()
    test_models_benchmark_endpoint()
    print("All Gate 4 tests passed successfully!")
