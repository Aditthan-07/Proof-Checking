from backend.config import settings


class ForensicFusionEngine:
    """
    Multi-modal Fusion Engine for Digital Forensics.
    Combines Image Forgery Probability and Text Statement Inconsistency Score
    into a unified Authenticity Score (0-100%) and generates structured plain-English audit reports.
    """
    def __init__(self, default_weight_image: float = None, default_weight_text: float = None):
        self.default_weight_image = default_weight_image if default_weight_image is not None else settings.default_weight_image
        self.default_weight_text = default_weight_text if default_weight_text is not None else settings.default_weight_text

    def fuse_evidence(
        self,
        image_result: dict,
        text_result: dict,
        weight_image: float = None,
        weight_text: float = None
    ) -> dict:
        """
        Executes weighted multi-modal evidence fusion.
        """
        w_img = max(0.0, float(weight_image if weight_image is not None else self.default_weight_image))
        w_txt = max(0.0, float(weight_text if weight_text is not None else self.default_weight_text))

        # Normalize weights so they sum to 1.0
        total_w = w_img + w_txt
        if total_w <= 0:
            w_img, w_txt = 0.5, 0.5
        else:
            w_img, w_txt = w_img / total_w, w_txt / total_w

        # Extract risk metrics and clamp safely to [0.0, 1.0]
        p_tamper = max(0.0, min(1.0, float(image_result.get("tamper_probability", 0.5))))
        s_inconsistent = max(0.0, min(1.0, float(text_result.get("inconsistency_score", 0.5))))

        # Combined Risk Score (0.0 = completely authentic, 1.0 = completely forged/inconsistent)
        combined_risk = (w_img * p_tamper) + (w_txt * s_inconsistent)

        # Authenticity Score percentage (100% = fully authentic, 0% = highly forged)
        authenticity_score = round(max(0.0, min(100.0, (1.0 - combined_risk) * 100.0)), 2)

        # Determine Verdict & Status Classification
        if authenticity_score >= settings.authentic_score_threshold:
            status = "AUTHENTIC"
            status_color = "#10B981"  # Emerald Green
            verdict_title = "HIGH AUTHENTICITY - VERIFIED EVIDENCE"
        elif authenticity_score >= settings.suspicious_score_threshold:
            status = "SUSPICIOUS"
            status_color = "#F59E0B"  # Amber Yellow
            verdict_title = "ELEVATED RISK - SUSPICIOUS ANOMALIES DETECTED"
        else:
            status = "FORGED / INCONSISTENT"
            status_color = "#EF4444"  # Coral Red
            verdict_title = "HIGH FORGERY RISK - REJECT EVIDENCE"

        # Generate Plain-English Explanation
        explanation = self._generate_explanation(
            authenticity_score=authenticity_score,
            status=status,
            image_result=image_result,
            text_result=text_result,
            p_tamper=p_tamper,
            s_inconsistent=s_inconsistent,
            w_img=w_img,
            w_txt=w_txt
        )

        return {
            "authenticity_score": authenticity_score,
            "status": status,
            "status_color": status_color,
            "verdict_title": verdict_title,
            "weights_used": {
                "image_weight": round(w_img, 2),
                "text_weight": round(w_txt, 2)
            },
            "modality_breakdown": {
                "image_tamper_risk_pct": round(p_tamper * 100, 2),
                "text_inconsistency_risk_pct": round(s_inconsistent * 100, 2)
            },
            "image_forensics": image_result,
            "text_forensics": text_result,
            "explanation": explanation
        }

    def _generate_explanation(
        self,
        authenticity_score: float,
        status: str,
        image_result: dict,
        text_result: dict,
        p_tamper: float,
        s_inconsistent: float,
        w_img: float,
        w_txt: float
    ) -> dict:
        """
        Synthesizes plain-English diagnostic explanations for human forensics reviewers.
        """
        triggering_modalities = []
        key_reasons = []

        # Check Image Modality Trigger
        if p_tamper > 0.45:
            triggering_modalities.append("Image Forgery (Modality 1)")
            ela_m = image_result.get("ela_metrics", {})
            variance = ela_m.get("residual_variance", 0)
            area_pct = ela_m.get("anomaly_area_pct", 0)
            key_reasons.append(
                f"Image analysis detected compression residual anomalies (ELA variance: {variance:.1f}, "
                f"high-residual anomaly coverage: {area_pct:.2f}%). Splicing or localized manipulation is likely."
            )
        else:
            key_reasons.append(
                "Image Error Level Analysis (ELA) shows uniform compression residuals consistent with an unmodified original photo."
            )

        # Check Forensic Metadata Signature
        meta_info = image_result.get("metadata_forensics", {})
        if meta_info.get("software_editing_detected"):
            sw_name = meta_info.get("software_signature", "Editing Software")
            key_reasons.append(
                f"Forensic Metadata Alert: File metadata contains digital editing signature ({sw_name})."
            )

        # Check Text Modality Trigger
        if s_inconsistent > 0.40:
            triggering_modalities.append("Text Statement Contradiction (Modality 2)")
            min_sim = text_result.get("min_similarity", 0)
            pairs = text_result.get("pairwise_analysis", [])
            flagged_pairs = [p for p in pairs if p.get("similarity_score", 1.0) < 0.55]
            
            if flagged_pairs:
                p_desc = f"Pair {flagged_pairs[0]['pair']} similarity dropped to {flagged_pairs[0]['similarity_score']*100:.1f}%."
            else:
                p_desc = f"Minimum statement pair similarity was {min_sim*100:.1f}%."
                
            key_reasons.append(
                f"Text consistency evaluation flagged contradictory witness/suspect statements ({p_desc})."
            )
        else:
            key_reasons.append(
                "Suspect statements demonstrate strong semantic alignment and narrative consistency."
            )

        # Build Summary Paragraph
        if not triggering_modalities:
            summary = (
                f"The overall Authenticity Score is {authenticity_score:.1f}%. Both the submitted image and witness "
                f"statements passed digital forensics verification with low risk scores across both modalities."
            )
            primary_flag = "None (Verified Authentic)"
        elif len(triggering_modalities) == 1:
            summary = (
                f"The evidence reached a {status} status with an Authenticity Score of {authenticity_score:.1f}%. "
                f"The flag was primarily triggered by {triggering_modalities[0]}."
            )
            primary_flag = triggering_modalities[0]
        else:
            summary = (
                f"CRITICAL WARNING: Evidence scored {authenticity_score:.1f}% Authenticity ({status}). "
                f"BOTH modalities (Image Forgery AND Text Statement Contradiction) triggered critical alerts, "
                f"indicating compound digital tampering and contradictory testimony."
            )
            primary_flag = "Multi-Modal (Both Image and Text)"

        return {
            "summary": summary,
            "primary_flag": primary_flag,
            "triggering_modalities": triggering_modalities,
            "findings_bullet_points": key_reasons,
            "recommendation": (
                "Accept evidence into digital case file." if status == "AUTHENTIC"
                else "Request secondary physical audit / raw file metadata inspection." if status == "SUSPICIOUS"
                else "Flag evidence as compromised/forged and exclude from official record."
            )
        }


# Global fusion instance
fusion_engine = ForensicFusionEngine()
