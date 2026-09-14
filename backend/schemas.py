from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., example="online")
    system: str = Field(..., example="Digital Forensics Multi-Modal Verifier")


class PresetCase(BaseModel):
    id: str
    name: str
    description: str
    expected_outcome: str
    image_b64: Optional[str] = None
    image_filename: Optional[str] = None
    statements: List[str]


class PresetsResponse(BaseModel):
    presets: List[PresetCase]


class VerificationRequestJson(BaseModel):
    image_b64: Optional[str] = Field(None, description="Base64-encoded image string")
    statements: List[str] = Field(..., min_items=2, description="List of at least 2 witness/suspect statements")
    weight_image: float = Field(0.5, ge=0.0, le=1.0, description="Weight allocated to image modality")
    weight_text: float = Field(0.5, ge=0.0, le=1.0, description="Weight allocated to text modality")


class ElaMetricsResponse(BaseModel):
    residual_variance: float
    spatial_block_cv: float
    block_discrepancy_range: float
    max_residual: float
    anomaly_area_pct: float


class ImageForensicsResponse(BaseModel):
    tamper_probability: float
    is_tampered: bool
    ela_metrics: Optional[ElaMetricsResponse] = None
    verdict: str
    details: str
    ela_image_b64: Optional[str] = None
    metadata_forensics: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class PairwiseAnalysisItem(BaseModel):
    pair: List[int]
    statement_1: str
    statement_2: str
    similarity_score: float
    status: str
    description: str


class TextForensicsResponse(BaseModel):
    inconsistency_score: float
    average_similarity: Optional[float] = None
    min_similarity: Optional[float] = None
    is_inconsistent: bool
    verdict: str
    details: str
    pairwise_analysis: List[PairwiseAnalysisItem] = []
    error: Optional[str] = None


class ExplanationResponse(BaseModel):
    summary: str
    primary_flag: str
    triggering_modalities: List[str]
    findings_bullet_points: List[str]
    recommendation: str


class VerificationResponse(BaseModel):
    authenticity_score: float
    status: str
    status_color: str
    verdict_title: str
    weights_used: Dict[str, float]
    modality_breakdown: Dict[str, float]
    image_forensics: ImageForensicsResponse
    text_forensics: TextForensicsResponse
    explanation: ExplanationResponse


class BatchCaseItem(BaseModel):
    case_id: str
    image_b64: Optional[str] = None
    statements: List[str]
    weight_image: float = 0.5
    weight_text: float = 0.5


class BatchVerificationRequest(BaseModel):
    cases: List[BatchCaseItem]


class BatchVerificationResponse(BaseModel):
    total_cases: int
    authentic_count: int
    suspicious_count: int
    forged_count: int
    average_score: float
    results: List[Dict[str, Any]]

