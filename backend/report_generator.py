import uuid
import datetime
from typing import Dict, Any


class ForensicReportGenerator:
    """
    Generates standardized forensic audit case reports
    for evidence verification packages.
    """
    @staticmethod
    def generate_case_report(verification_data: Dict[str, Any], case_name: str = "Forensic Examination") -> Dict[str, Any]:
        """
        Creates a structured digital forensics report object.
        """
        report_id = f"CASE-{datetime.datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        timestamp_utc = datetime.datetime.utcnow().isoformat() + "Z"

        image_forensics = verification_data.get("image_forensics", {})
        text_forensics = verification_data.get("text_forensics", {})
        explanation = verification_data.get("explanation", {})
        meta = image_forensics.get("metadata_forensics", {})
        hashes = meta.get("hashes", {})

        report = {
            "case_metadata": {
                "report_id": report_id,
                "case_name": case_name,
                "generated_at_utc": timestamp_utc,
                "examiner_tool": "Proof Checking Multi-Modal Forensics Engine v1.0",
                "evidence_hash_sha256": hashes.get("sha256", "N/A"),
                "evidence_hash_md5": hashes.get("md5", "N/A"),
                "evidence_size_bytes": hashes.get("byte_size", 0)
            },
            "overall_verdict": {
                "authenticity_score": verification_data.get("authenticity_score"),
                "status": verification_data.get("status"),
                "verdict_title": verification_data.get("verdict_title"),
                "primary_flag": explanation.get("primary_flag"),
                "recommendation": explanation.get("recommendation")
            },
            "modality_1_image_findings": {
                "tamper_probability": image_forensics.get("tamper_probability"),
                "is_tampered": image_forensics.get("is_tampered"),
                "verdict": image_forensics.get("verdict"),
                "details": image_forensics.get("details"),
                "ela_metrics": image_forensics.get("ela_metrics")
            },
            "modality_2_text_findings": {
                "inconsistency_score": text_forensics.get("inconsistency_score"),
                "is_inconsistent": text_forensics.get("is_inconsistent"),
                "average_similarity": text_forensics.get("average_similarity"),
                "verdict": text_forensics.get("verdict"),
                "statement_count": len(text_forensics.get("pairwise_analysis", [])) + 1
            },
            "findings_summary": explanation.get("findings_bullet_points", []),
            "chain_of_custody": {
                "hash_algorithm": "SHA-256 / MD5",
                "signature_status": "AUTHENTICATED_BY_MODEL",
                "audit_trail": "Automated deterministic multi-modal forensic evaluation"
            }
        }
        return report

    @classmethod
    def generate_markdown_summary(cls, report: Dict[str, Any]) -> str:
        """
        Converts the case report into a clean, printable Markdown summary.
        """
        meta = report["case_metadata"]
        verdict = report["overall_verdict"]
        img = report["modality_1_image_findings"]
        txt = report["modality_2_text_findings"]

        findings = "\n".join([f"- {item}" for item in report.get("findings_summary", [])])

        md = f"""# DIGITAL FORENSICS EXAMINATION REPORT
**Report ID**: {meta['report_id']}  
**Case Title**: {meta['case_name']}  
**Examination Date (UTC)**: {meta['generated_at_utc']}  
**Evidence SHA-256**: `{meta['evidence_hash_sha256']}`  

---

### EXECUTIVE SUMMARY
- **Authenticity Score**: **{verdict['authenticity_score']}%**
- **Forensic Status**: **{verdict['status']}**
- **Verdict**: {verdict['verdict_title']}
- **Primary Flag**: {verdict['primary_flag']}
- **Actionable Recommendation**: {verdict['recommendation']}

---

### MODALITY ANALYSIS
#### 1. Image Forgery & Compression Residuals (ELA)
- **Tamper Probability**: {img.get('tamper_probability', 0) * 100:.1f}%
- **Tamper Detected**: {img.get('is_tampered')}
- **Analysis Details**: {img.get('details')}

#### 2. Text Statement Cross-Consistency
- **Inconsistency Score**: {txt.get('inconsistency_score', 0) * 100:.1f}%
- **Inconsistency Flagged**: {txt.get('is_inconsistent')}
- **Analysis Details**: {txt.get('verdict')}

---

### KEY DIAGNOSTIC FINDINGS
{findings}

---
*Report certified by Proof Checking Forensics Engine.*
"""
        return md


# Global report generator
report_generator = ForensicReportGenerator()
