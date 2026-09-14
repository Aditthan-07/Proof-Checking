import os
import json
import base64
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# Import modular backend components
from backend.image_model import detector as image_detector
from backend.text_model import checker as text_checker
from backend.fusion import fusion_engine
from backend.report_generator import report_generator
from backend import schemas

from backend.config import settings

app = FastAPI(
    title=settings.app_title,
    description="A multi-modal digital forensics system fusing Image Forgery Detection (ELA + PyTorch CNN) and Text Statement Consistency (SentenceTransformers).",
    version=settings.app_version
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
SAMPLE_DATA_DIR = os.path.join(BASE_DIR, "sample_data")

# Mount frontend static directory if exists
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
async def get_index():
    """
    Serves main forensic verification web page.
    """
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Proof Checking in Deep Learning API</h1><p>Frontend index.html not found. Access API documentation at <a href='/docs'>/docs</a>.</p>"


@app.get("/api/health", response_model=schemas.HealthResponse)
async def health_check():
    return {"status": "online", "system": "Digital Forensics Multi-Modal Verifier"}


@app.get("/api/presets", response_model=schemas.PresetsResponse)
async def get_presets():
    """
    Returns pre-packaged forensic case presets for one-click testing during project demos/vivas.
    """
    authentic_img_path = os.path.join(SAMPLE_DATA_DIR, "authentic_accident.jpg")
    spliced_img_path = os.path.join(SAMPLE_DATA_DIR, "spliced_crime_scene.jpg")

    def load_b64(path):
        if os.path.exists(path):
            with open(path, "rb") as f:
                return f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode('utf-8')}"
        return None

    presets = [
        {
            "id": "preset_authentic",
            "name": "Case #101: Authentic Traffic Collision Report",
            "description": "Unmodified camera photo + mutually consistent eyewitness statements.",
            "expected_outcome": "AUTHENTIC (Score ~ 85-95%)",
            "image_b64": load_b64(authentic_img_path),
            "image_filename": "authentic_accident.jpg",
            "statements": [
                "The red sedan was travelling east on Main Street when the blue hatchback entered the intersection.",
                "I was standing near the traffic light on Main St and saw the red car proceeding straight when the blue vehicle pulled out."
            ]
        },
        {
            "id": "preset_forged",
            "name": "Case #204: Spliced Crime Scene & Conflicting Suspect Testimony",
            "description": "Photoshop spliced parking structure photo + severely contradictory suspect statements.",
            "expected_outcome": "FORGED / HIGH RISK (Score ~ 10-35%)",
            "image_b64": load_b64(spliced_img_path),
            "image_filename": "spliced_crime_scene.jpg",
            "statements": [
                "I was never present at the parking structure on August 25th and did not leave any green container at the scene.",
                "The suspect was clearly visible placing the green container near the parking column around 14:30."
            ]
        },
        {
            "id": "preset_mixed",
            "name": "Case #309: Subtle Image Compression & Minor Witness Discrepancy",
            "description": "Re-saved image with slight residual noise + minor detail variations.",
            "expected_outcome": "SUSPICIOUS (Score ~ 55-70%)",
            "image_b64": load_b64(authentic_img_path),
            "image_filename": "authentic_accident.jpg",
            "statements": [
                "The accident occurred precisely at 2:30 PM on a clear sunny afternoon.",
                "It was approximately 2:45 PM and starting to get overcast when the vehicles collided."
            ]
        }
    ]
    return {"presets": presets}


@app.post("/api/verify")
async def verify_evidence(
    file: UploadFile = File(None),
    image_b64: str = Form(None),
    statements: str = Form(...),
    weight_image: float = Form(0.5),
    weight_text: float = Form(0.5)
):
    """
    Main Multi-Modal Verification Endpoint.
    Fuses image tamper detection and text statement consistency check.
    """
    # 1. Parse Image Bytes
    image_bytes = None
    if file is not None:
        image_bytes = await file.read()
    elif image_b64 is not None:
        try:
            if "," in image_b64:
                image_b64 = image_b64.split(",")[1]
            image_bytes = base64.b64decode(image_b64)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid Base64 image payload: {str(e)}")

    if image_bytes is None or len(image_bytes) == 0:
        raise HTTPException(status_code=400, detail="An evidence image file (or Base64 string) is required.")

    # 2. Parse Suspect Statements
    statement_list = []
    try:
        parsed_json = json.loads(statements)
        if isinstance(parsed_json, list):
            statement_list = parsed_json
        elif isinstance(parsed_json, str):
            statement_list = [parsed_json]
    except Exception:
        # Fallback line-delimited or comma-delimited parse
        statement_list = [s.strip() for s in statements.split("\n") if s.strip()]

    if len(statement_list) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 2 suspect statements are required for cross-consistency analysis."
        )

    # 3. Modality 1: Image Forgery Detection (ELA + PyTorch CNN)
    image_analysis = image_detector.analyze_image(image_bytes)

    # 4. Modality 2: Text Statement Consistency Check (Sentence Transformers)
    text_analysis = text_checker.analyze_statements(statement_list)

    # 5. Fusion Engine Execution
    fusion_result = fusion_engine.fuse_evidence(
        image_result=image_analysis,
        text_result=text_analysis,
        weight_image=weight_image,
        weight_text=weight_text
    )

    return JSONResponse(content=fusion_result)


@app.post("/api/verify-json", response_model=schemas.VerificationResponse)
async def verify_evidence_json(payload: schemas.VerificationRequestJson):
    """
    JSON-based verification endpoint for direct programmatic API integration.
    """
    if not payload.image_b64:
        raise HTTPException(status_code=400, detail="An evidence image Base64 string is required.")
    try:
        raw_b64 = payload.image_b64
        if "," in raw_b64:
            raw_b64 = raw_b64.split(",")[1]
        image_bytes = base64.b64decode(raw_b64)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid Base64 image payload: {str(e)}")

    if len(payload.statements) < 2:
        raise HTTPException(status_code=400, detail="At least 2 suspect statements are required.")

    image_analysis = image_detector.analyze_image(image_bytes)
    text_analysis = text_checker.analyze_statements(payload.statements)
    fusion_result = fusion_engine.fuse_evidence(
        image_result=image_analysis,
        text_result=text_analysis,
        weight_image=payload.weight_image,
        weight_text=payload.weight_text
    )
    return JSONResponse(content=fusion_result)


@app.post("/api/export-report")
async def export_forensic_report(
    verification_data: dict,
    case_name: str = "Forensic Verification Examination",
    format: str = "json"
):
    """
    Exports verification results as a certified digital forensics report (JSON or Markdown).
    """
    report = report_generator.generate_case_report(verification_data, case_name=case_name)
    if format.lower() == "markdown":
        md = report_generator.generate_markdown_summary(report)
        return {"report_id": report["case_metadata"]["report_id"], "format": "markdown", "content": md}
    return JSONResponse(content=report)


@app.post("/api/batch-verify", response_model=schemas.BatchVerificationResponse)
async def batch_verify_evidence(payload: schemas.BatchVerificationRequest):
    """
    Batch endpoint to process multiple forensic evidence cases and generate comparative triage statistics.
    """
    if not payload.cases:
        raise HTTPException(status_code=400, detail="At least one case is required in batch payload.")

    results = []
    auth_count = 0
    susp_count = 0
    forged_count = 0
    scores = []

    for item in payload.cases:
        # Image
        if item.image_b64:
            raw_b64 = item.image_b64.split(",")[1] if "," in item.image_b64 else item.image_b64
            img_bytes = base64.b64decode(raw_b64)
            img_res = image_detector.analyze_image(img_bytes)
        else:
            img_res = {
                "tamper_probability": 0.5,
                "is_tampered": False,
                "verdict": "No image provided for this batch item",
                "details": "Skipped image modality analysis."
            }

        txt_res = text_checker.analyze_statements(item.statements)
        fused = fusion_engine.fuse_evidence(
            image_result=img_res,
            text_result=txt_res,
            weight_image=item.weight_image,
            weight_text=item.weight_text
        )

        score = fused["authenticity_score"]
        status = fused["status"]
        scores.append(score)

        if status == "AUTHENTIC":
            auth_count += 1
        elif status == "SUSPICIOUS":
            susp_count += 1
        else:
            forged_count += 1

        results.append({
            "case_id": item.case_id,
            "verification": fused
        })

    avg_score = round(float(sum(scores) / len(scores)), 2) if scores else 0.0

    return {
        "total_cases": len(payload.cases),
        "authentic_count": auth_count,
        "suspicious_count": susp_count,
        "forged_count": forged_count,
        "average_score": avg_score,
        "results": results
    }

