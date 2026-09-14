import os
import sys
import argparse
import json

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.image_model import detector
from backend.text_model import checker
from backend.fusion import fusion_engine
from backend.report_generator import report_generator


def parse_args():
    parser = argparse.ArgumentParser(
        description="Proof Checking in Deep Learning - CLI Digital Forensic Evidence Verifier",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--image", "-i",
        required=True,
        help="Path to the evidence image file (JPEG, PNG, etc.)"
    )
    parser.add_argument(
        "--statement", "-s",
        action="append",
        required=True,
        help="Suspect or witness statement text (specify at least twice for cross-examination)"
    )
    parser.add_argument(
        "--weight-image", "-wi",
        type=float,
        default=0.5,
        help="Relative fusion weight for Image modality [0.0 - 1.0]"
    )
    parser.add_argument(
        "--weight-text", "-wt",
        type=float,
        default=0.5,
        help="Relative fusion weight for Text modality [0.0 - 1.0]"
    )
    parser.add_argument(
        "--export", "-o",
        help="Optional destination file path to save forensic report (.json or .md)"
    )
    parser.add_argument(
        "--case-name",
        default="CLI Investigation Case",
        help="Human-readable case identifier for the audit report"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if not os.path.exists(args.image):
        print(f"[ERROR] Evidence image file not found: {args.image}", file=sys.stderr)
        sys.exit(1)

    if len(args.statement) < 2:
        print("[ERROR] At least 2 statements are required for cross-consistency analysis (-s '...' -s '...')", file=sys.stderr)
        sys.exit(1)

    print("\n" + "=" * 65)
    print(" DIGITAL FORENSICS EVIDENCE VERIFICATION ENGINE (CLI) ")
    print("=" * 65)
    print(f" Evidence Image : {os.path.abspath(args.image)}")
    print(f" Statements ({len(args.statement)}) :")
    for idx, stmt in enumerate(args.statement, 1):
        print(f"   [{idx}] \"{stmt}\"")
    print("-" * 65)

    # 1. Image Modality
    print("[*] Performing Error Level Analysis (ELA) and ResNet18 inference...")
    with open(args.image, "rb") as f:
        img_bytes = f.read()
    image_result = detector.analyze_image(img_bytes)

    # 2. Text Modality
    print("[*] Computing SentenceTransformer cross-statement embeddings...")
    text_result = checker.analyze_statements(args.statement)

    # 3. Fusion Engine
    print("[*] Fusing multi-modal forensic probabilities...")
    fusion_result = fusion_engine.fuse_evidence(
        image_result=image_result,
        text_result=text_result,
        weight_image=args.weight_image,
        weight_text=args.weight_text
    )

    score = fusion_result["authenticity_score"]
    status = fusion_result["status"]
    explanation = fusion_result["explanation"]
    meta = image_result.get("metadata_forensics", {})
    hashes = meta.get("hashes", {})

    print("\n" + "=" * 65)
    print(f" FORENSIC VERDICT: {status}")
    print(f" AUTHENTICITY SCORE: {score}%")
    print("=" * 65)
    print(f" Evidence SHA-256 : {hashes.get('sha256', 'N/A')}")
    print(f" Image Tamper Prob: {image_result.get('tamper_probability', 0)*100:.1f}% ({'TAMPERED' if image_result.get('is_tampered') else 'AUTHENTIC'})")
    print(f" Text Inconsistency: {text_result.get('inconsistency_score', 0)*100:.1f}% ({'INCONSISTENT' if text_result.get('is_inconsistent') else 'CONSISTENT'})")
    print(f" Recommendation   : {explanation.get('recommendation')}")
    print("-" * 65)
    print(" Diagnostic Findings:")
    for reason in explanation.get("findings_bullet_points", []):
        print(f"   - {reason}")
    print("=" * 65)

    if args.export:
        report = report_generator.generate_case_report(fusion_result, case_name=args.case_name)
        if args.export.endswith(".md"):
            content = report_generator.generate_markdown_summary(report)
            with open(args.export, "w", encoding="utf-8") as f:
                f.write(content)
        else:
            with open(args.export, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
        print(f"[+] Certified Forensic Report successfully saved to: {args.export}\n")


if __name__ == "__main__":
    main()
