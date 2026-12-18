import os
import sys
import hashlib

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.metadata_forensics import metadata_extractor
from backend.report_generator import report_generator


def test_metadata_hashes():
    data = b"Forensic sample evidence bytes 2026"
    expected_sha256 = hashlib.sha256(data).hexdigest()
    expected_md5 = hashlib.md5(data).hexdigest()

    res = metadata_extractor.compute_hashes(data)
    res_repeat = metadata_extractor.compute_hashes(data)
    assert res["sha256"] == expected_sha256 == res_repeat["sha256"]
    assert res["md5"] == expected_md5 == res_repeat["md5"]
    assert res["byte_size"] == len(data)
    print("[OK] metadata hashes test passed")


def test_metadata_sample_image():
    sample_img = os.path.join(PROJECT_ROOT, "sample_data", "authentic_accident.jpg")
    with open(sample_img, "rb") as f:
        img_bytes = f.read()

    meta = metadata_extractor.analyze_metadata(img_bytes)
    assert "hashes" in meta
    assert len(meta["hashes"]["sha256"]) == 64
    assert "risk_indicator" in meta
    print(f"[OK] metadata analysis test passed: risk_indicator={meta['risk_indicator']}")


def test_report_generation():
    mock_data = {
        "authenticity_score": 75.0,
        "status": "SUSPICIOUS",
        "verdict_title": "SUSPICIOUS ANOMALIES",
        "image_forensics": {
            "tamper_probability": 0.48,
            "is_tampered": True,
            "verdict": "Moderate compression inconsistency",
            "details": "Block variation detected",
            "metadata_forensics": {
                "hashes": {
                    "sha256": "1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef",
                    "md5": "1234567890abcdef1234567890abcdef",
                    "byte_size": 1024
                }
            }
        },
        "text_forensics": {
            "inconsistency_score": 0.35,
            "is_inconsistent": False,
            "verdict": "Minor variation",
            "pairwise_analysis": []
        },
        "explanation": {
            "summary": "Forensic test summary.",
            "primary_flag": "Image Modality",
            "recommendation": "Perform manual review.",
            "findings_bullet_points": ["Inconsistency in block 4"]
        }
    }

    report = report_generator.generate_case_report(mock_data, case_name="Field Test Case")
    assert report["case_metadata"]["case_name"] == "Field Test Case"
    assert report["case_metadata"]["report_id"].startswith("CASE-")
    assert report["overall_verdict"]["authenticity_score"] == 75.0

    markdown = report_generator.generate_markdown_summary(report)
    assert "# DIGITAL FORENSICS EXAMINATION REPORT" in markdown
    assert "Field Test Case" in markdown
    print("[OK] report generator test passed")


def test_fusion_score_clamping_and_negative_weights():
    from backend.fusion import ForensicFusionEngine

    engine = ForensicFusionEngine()
    res = engine.fuse_evidence(
        image_result={"tamper_probability": 1.8},
        text_result={"inconsistency_score": -0.4},
        weight_image=-1.0,
        weight_text=-2.0,
    )
    assert res["weights_used"] == {"image_weight": 0.5, "text_weight": 0.5}
    assert res["modality_breakdown"]["image_tamper_risk_pct"] == 100.0
    assert res["modality_breakdown"]["text_inconsistency_risk_pct"] == 0.0
    assert 0.0 <= res["authenticity_score"] <= 100.0


if __name__ == "__main__":
    test_metadata_hashes()
    test_metadata_sample_image()
    test_report_generation()
    print("All forensic module unit tests passed!")
