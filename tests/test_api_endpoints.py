import os
import sys
from fastapi.testclient import TestClient

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.app import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "Digital Forensics" in data["system"]


def test_presets_endpoint():
    response = client.get("/api/presets")
    assert response.status_code == 200
    data = response.json()
    assert "presets" in data
    assert len(data["presets"]) >= 3
    preset_ids = [p["id"] for p in data["presets"]]
    assert "preset_authentic" in preset_ids
    assert "preset_forged" in preset_ids


def test_verify_missing_parameters():
    # Calling verify without statements or image should return 400 or 422
    response = client.post("/api/verify", data={"statements": "Only one statement"})
    assert response.status_code in [400, 422]


def test_export_report_json():
    mock_verification = {
        "authenticity_score": 88.5,
        "status": "AUTHENTIC",
        "verdict_title": "HIGH AUTHENTICITY",
        "explanation": {
            "summary": "Sample test verification passed.",
            "primary_flag": "None",
            "findings_bullet_points": ["Uniform ELA compression residuals"],
            "recommendation": "Accept evidence"
        },
        "image_forensics": {
            "tamper_probability": 0.12,
            "is_tampered": False,
            "verdict": "Authentic photo",
            "details": "Uniform compression",
            "metadata_forensics": {
                "hashes": {
                    "sha256": "abcdef1234567890",
                    "md5": "1234567890abcdef",
                    "byte_size": 2048
                }
            }
        },
        "text_forensics": {
            "inconsistency_score": 0.15,
            "is_inconsistent": False,
            "average_similarity": 0.85,
            "verdict": "Consistent statements",
            "pairwise_analysis": [{"pair": [1, 2]}]
        }
    }

    response = client.post("/api/export-report", json=mock_verification)
    assert response.status_code == 200
    report = response.json()
    assert "case_metadata" in report
    assert report["case_metadata"]["evidence_hash_sha256"] == "abcdef1234567890"
    assert report["overall_verdict"]["authenticity_score"] == 88.5


def test_export_report_markdown():
    mock_verification = {
        "authenticity_score": 92.0,
        "status": "AUTHENTIC",
        "verdict_title": "HIGH AUTHENTICITY",
        "explanation": {
            "summary": "Sample test verification passed.",
            "primary_flag": "None",
            "findings_bullet_points": ["Uniform ELA compression residuals"],
            "recommendation": "Accept evidence"
        },
        "image_forensics": {
            "tamper_probability": 0.08,
            "is_tampered": False,
            "verdict": "Authentic photo",
            "details": "Uniform compression"
        },
        "text_forensics": {
            "inconsistency_score": 0.10,
            "is_inconsistent": False,
            "verdict": "Consistent statements"
        }
    }

    response = client.post("/api/export-report?format=markdown", json=mock_verification)
    assert response.status_code == 200
    data = response.json()
    assert data["format"] == "markdown"
    assert "DIGITAL FORENSICS EXAMINATION REPORT" in data["content"]


if __name__ == "__main__":
    test_health_endpoint()
    test_presets_endpoint()
    test_verify_missing_parameters()
    test_export_report_json()
    test_export_report_markdown()
    print("All API endpoint tests passed successfully!")
