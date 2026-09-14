import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class ForensicSettings:
    """
    Centralized configuration management for the Digital Forensics engine.
    Supports overriding parameters via OS environment variables.
    """
    app_title: str = "Proof Checking in Deep Learning - Forensic Evidence Verifier"
    app_version: str = "1.0.0"
    
    # ELA Parameters
    ela_quality: int = field(default_factory=lambda: int(os.getenv("ELA_QUALITY", "90")))
    ela_scale: float = field(default_factory=lambda: float(os.getenv("ELA_SCALE", "20.0")))
    grid_size: int = field(default_factory=lambda: int(os.getenv("GRID_SIZE", "8")))

    # Detection Thresholds
    tamper_threshold: float = field(default_factory=lambda: float(os.getenv("TAMPER_THRESHOLD", "0.45")))
    inconsistency_threshold: float = field(default_factory=lambda: float(os.getenv("INCONSISTENCY_THRESHOLD", "0.40")))
    authentic_score_threshold: float = field(default_factory=lambda: float(os.getenv("AUTHENTIC_THRESHOLD", "80.0")))
    suspicious_score_threshold: float = field(default_factory=lambda: float(os.getenv("SUSPICIOUS_THRESHOLD", "50.0")))

    # Default Modality Weights
    default_weight_image: float = field(default_factory=lambda: float(os.getenv("DEFAULT_WEIGHT_IMAGE", "0.5")))
    default_weight_text: float = field(default_factory=lambda: float(os.getenv("DEFAULT_WEIGHT_TEXT", "0.5")))

    # NLP Model Configuration
    text_model_name: str = field(default_factory=lambda: os.getenv("TEXT_MODEL_NAME", "all-MiniLM-L6-v2"))

    # CORS
    cors_allowed_origins: List[str] = field(default_factory=lambda: os.getenv("CORS_ORIGINS", "*").split(","))


settings = ForensicSettings()
