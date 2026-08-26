import os
import sys

# Add project root directory to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.image_model import detector
from backend.text_model import checker
from backend.fusion import fusion_engine


def test_image_model():
    print("\n--- Testing Modality 1: Image Forgery Detection ---")
    authentic_path = os.path.join(PROJECT_ROOT, "sample_data", "authentic_accident.jpg")
    spliced_path = os.path.join(PROJECT_ROOT, "sample_data", "spliced_crime_scene.jpg")

    with open(authentic_path, "rb") as f:
        res_auth = detector.analyze_image(f.read())
    print(f"Authentic Sample -> Tamper Prob: {res_auth['tamper_probability']}, Is Tampered: {res_auth['is_tampered']}")
    print(f"Verdict: {res_auth['verdict']}")

    with open(spliced_path, "rb") as f:
        res_spliced = detector.analyze_image(f.read())
    print(f"Spliced Sample   -> Tamper Prob: {res_spliced['tamper_probability']}, Is Tampered: {res_spliced['is_tampered']}")
    print(f"Verdict: {res_spliced['verdict']}")

    assert res_auth["tamper_probability"] < res_spliced["tamper_probability"], "Spliced sample must have higher tamper probability than authentic!"
    print("[OK] Image model tests passed!")


def test_text_model():
    print("\n--- Testing Modality 2: Text Statement Consistency ---")
    consistent_stmts = [
        "The red sedan was travelling east on Main Street when the collision occurred.",
        "I saw the red car driving straight along Main Street before the crash."
    ]
    contradictory_stmts = [
        "I was never present at the parking structure on August 25th.",
        "The suspect was seen placing a container at the parking structure on August 25th."
    ]

    res_cons = checker.analyze_statements(consistent_stmts)
    print(f"Consistent Statements -> Inconsistency Score: {res_cons['inconsistency_score']}, Is Inconsistent: {res_cons['is_inconsistent']}")

    res_contra = checker.analyze_statements(contradictory_stmts)
    print(f"Contradictory Statements -> Inconsistency Score: {res_contra['inconsistency_score']}, Is Inconsistent: {res_contra['is_inconsistent']}")

    assert res_cons["inconsistency_score"] < res_contra["inconsistency_score"], "Contradictory statements must have higher inconsistency score!"
    print("[OK] Text model tests passed!")


def test_fusion_pipeline():
    print("\n--- Testing Multi-Modal Fusion Engine ---")
    authentic_path = os.path.join(PROJECT_ROOT, "sample_data", "authentic_accident.jpg")
    spliced_path = os.path.join(PROJECT_ROOT, "sample_data", "spliced_crime_scene.jpg")

    with open(authentic_path, "rb") as f:
        img_auth = detector.analyze_image(f.read())
    with open(spliced_path, "rb") as f:
        img_spliced = detector.analyze_image(f.read())

    text_cons = checker.analyze_statements([
        "The red car proceeded straight along Main Street.",
        "The red sedan was heading east down Main Street."
    ])
    text_contra = checker.analyze_statements([
        "I was nowhere near the building on Monday.",
        "The suspect was spotted outside the building on Monday."
    ])

    fusion_auth = fusion_engine.fuse_evidence(img_auth, text_cons)
    print(f"Fusion Authentic Case -> Score: {fusion_auth['authenticity_score']}%, Status: {fusion_auth['status']}")
    print(f"Explanation: {fusion_auth['explanation']['summary']}")

    fusion_forged = fusion_engine.fuse_evidence(img_spliced, text_contra)
    print(f"Fusion Forged Case    -> Score: {fusion_forged['authenticity_score']}%, Status: {fusion_forged['status']}")
    print(f"Explanation: {fusion_forged['explanation']['summary']}")

    assert fusion_auth["authenticity_score"] > fusion_forged["authenticity_score"], "Authentic case score must be higher than forged case!"
    print("[OK] Fusion engine tests passed!")


if __name__ == "__main__":
    test_image_model()
    test_text_model()
    test_fusion_pipeline()
    print("\n[SUCCESS] ALL PIPELINE TESTS PASSED SUCCESSFULLY!")
