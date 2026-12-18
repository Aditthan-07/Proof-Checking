# Proof Checking in Deep Learning: Digital Forensics Evidence Verification

[![CI](https://github.com/Aditthan-07/Proof-Checking/actions/workflows/ci.yml/badge.svg)](https://github.com/Aditthan-07/Proof-Checking/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

> A multi-modal digital forensics system that verifies evidence integrity by fusing Error Level Analysis (ELA) with PyTorch deep learning and SentenceTransformer semantic consistency checking into an automated authenticity audit.


---

## Overview

In legal investigations, insurance triage, and digital forensics, verifying evidence requires analyzing both visual artifacts and witness testimonies. Single-modality checks often fail when image manipulation is subtle or witness testimony contains semantic contradictions.

**Proof Checking in Deep Learning** addresses this challenge through an automated multi-modal verification pipeline. It evaluates image compression residuals using computer vision, validates testimonial coherence using transformer-based NLP, inspects EXIF metadata for tampering footprints, and synthesizes these indicators into an interpretable **Authenticity Score (0–100%)** accompanied by plain-English diagnostic audit reports.


---

## Architecture & Workflow

```
                             +-------------------------------+
                             |    Submitted Case Evidence    |
                             +---------------+---------------+
                                             |
                     +-----------------------+-----------------------+
                     |                       |                       |
                     v                       v                       v
          +--------------------+  +--------------------+  +--------------------+
          |  Modality 1: Image |  |  Modality 2: Text  |  | Metadata Forensics |
          +--------------------+  +--------------------+  +--------------------+
          | • 90% JPEG ELA     |  | • Sentence-        |  | • EXIF Tag Parsing |
          |   Residual Map     |  |   Transformers     |  | • Software Traces  |
          | • ResNet18 CNN     |  |   (all-MiniLM-L6)  |  |   (Photoshop/GIMP) |
          |   Classifier       |  | • Cosine Sim Matrix|  | • Hardware Profile |
          | • Spatial Block    |  | • Negation Contrad-|  | • SHA-256 & MD5    |
          |   Variance Metric  |  |   iction Detection |  |   Evidence Hash    |
          +---------+----------+  +---------+----------+  +---------+----------+
                    |                       |                       |
                    | P_tamper [0, 1]       | S_inconsist [0, 1]    | Audit Trail
                    +-----------------------+-----------------------+
                                            |
                                            v
                             +-------------------------------+
                             |     Forensic Fusion Engine    |
                             +-------------------------------+
                             | • Dynamic Weighted Risk Score |
                             | • Authenticity Gauge (0-100%) |
                             | • Categorical Triage Verdict  |
                             | • Plain-English Action Items  |
                             +---------------+---------------+
                                             |
                     +-----------------------+-----------------------+
                     |                       |                       |
                     v                       v                       v
          +--------------------+  +--------------------+  +--------------------+
          |  Cyber Dark-Mode   |  |   REST API & CLI   |  | Certified Forensic |
          |   Web Dashboard    |  |  Batch Processing  |  |   Audit Reports    |
          |  (Interactive UI)  |  |   Automation Endpt |  |  (JSON / Markdown) |
          +--------------------+  +--------------------+  +--------------------+
```


---

## Key Features

### 1. Image Forgery Detection (ELA + ResNet18 CNN)
- **Error Level Analysis (ELA)**: Recompresses input images at a baseline JPEG quality factor (default: `90%`) and computes amplified pixel difference residuals ($\text{residual} = |I_{\text{original}} - I_{\text{recompressed}}| \times \text{scale}$). Spliced elements or cloned regions exhibit divergent compression error levels compared to original background regions.
- **Deep Learning Classification**: Employs a fine-tuned PyTorch ResNet18 convolutional neural network configured to classify compression residual patterns, yielding a tamper probability ($P_{\text{tamper}} \in [0.0, 1.0]$).
- **Spatial Block Discrepancy & Heatmaps**: Analyzes localized $8 \times 8$ grid coefficient variance and generates base64-encoded visual heatmaps highlighting suspicious, high-variance regions for direct dashboard inspection.


### 2. Text Statement Cross-Consistency Engine
- **Dense Vector Embeddings**: Utilizes the `all-MiniLM-L6-v2` SentenceTransformer architecture to encode two or more witness/suspect statements into dense 384-dimensional semantic vector representations.
- **Pairwise Cosine Similarity**: Computes cross-statement cosine similarity matrices to quantitatively assess mutual semantic alignment across all submitted testimonies.
- **Contradiction & Negation Detection**: Implements lexical polarity and negation pattern detection (`not`, `never`, `wasn't`, `denied`, etc.) that applies semantic contradiction penalties when statements exhibit high lexical overlap but inverted logical truth values.


### 3. Metadata Forensics & Cryptographic Chain of Custody
- **EXIF Header Inspection**: Extracts camera make/model, original acquisition timestamps (`DateTimeOriginal`), and capture parameters to verify physical hardware provenance.
- **Editing Software Fingerprinting**: Scans metadata software fields against known editing signatures (`Photoshop`, `GIMP`, `Lightroom`, `Canva`, `Snapseed`, `Pixelmator`) to flag post-capture tampering.
- **Cryptographic Hashes**: Computes SHA-256 and MD5 integrity hashes on all ingested evidence payloads to ensure chain of custody integrity suitable for forensic audit readiness.


### 4. Multi-Modal Fusion Engine & Scoring
- **Dynamic Weighted Fusion**: Combines image tamper probability ($P_{\text{tamper}}$) and text inconsistency score ($S_{\text{text}}$) using user-configurable weights ($w_{\text{img}}, w_{\text{txt}}$):
  $$\text{Authenticity Score} = \max\left(0.0, \min\left(100.0, \left(1.0 - \left(w_{\text{img}} \cdot P_{\text{tamper}} + w_{\text{txt}} \cdot S_{\text{text}}\right)\right) \times 100\%\right)\right)$$
- **Tri-State Verdict Classification**:
  - **Authentic ($\ge 80\%$)**: High evidence consistency; accepted for processing.
  - **Suspicious ($50\% - 79\%$)**: Anomalies detected; flagged for secondary manual forensic inspection.
  - **Forged / Inconsistent ($< 50\%$)**: High tampering probability or severe testimonial contradictions; rejected.
- **Automated Diagnostic Findings**: Translates numerical metrics into plain-English forensic findings highlighting the root cause of flags and actionable investigator recommendations.


### 5. Forensic Reporting & Batch Triage
- **Exportable Case Reports**: Generates structured, timestamped audit reports in JSON and printable Markdown formats featuring unique report IDs, SHA-256 evidence hashes, modular breakdowns, and chain of custody metadata.
- **High-Throughput Batch Triage**: Provides a dedicated batch verification endpoint (`/api/batch-verify`) capable of evaluating multiple forensic cases in a single payload, generating comparative metrics (total cases, triage distributions, and mean score).


---

## Tech Stack

| Domain | Technologies |
| :--- | :--- |
| **Backend Framework** | FastAPI, Uvicorn, Pydantic, Python-Multipart |
| **Computer Vision & Deep Learning** | PyTorch, Torchvision (ResNet18), Pillow, OpenCV, NumPy |
| **Natural Language Processing** | SentenceTransformers (`all-MiniLM-L6-v2`), Scikit-Learn |
| **Frontend Dashboard** | HTML5, CSS3 (Forensic Dark Theme), Modern ES6+ JavaScript |
| **DevOps & Containerization** | Docker, Docker Compose, GitHub Actions CI |
| **Forensic Utilities & CLI** | Argparse, Hashlib (SHA-256 / MD5), ExifTags |


---

## Project Structure

```
Proof-Checking/
├── .github/
│   └── workflows/
│       └── ci.yml                # Automated CI pipeline (lint, unit & API tests)
├── backend/
│   ├── app.py                   # FastAPI application, routing, and endpoint handlers
│   ├── config.py                # Centralized environment configuration and settings
│   ├── fusion.py                # Multi-modal fusion scoring and explanation engine
│   ├── image_model.py           # ELA pre-processor and PyTorch ResNet18 classifier
│   ├── metadata_forensics.py    # EXIF extractor, software fingerprinting, hash auditing
│   ├── report_generator.py      # Forensic audit report generation (JSON / Markdown)
│   ├── schemas.py               # Pydantic data schemas for request/response validation
│   └── text_model.py            # SentenceTransformers cross-consistency and contradiction model
├── frontend/
│   ├── app.js                   # UI logic, API client, animated gauge, and ELA rendering
│   ├── index.html               # Forensic dashboard layout and preset demo cases
│   └── style.css                # Professional cyber-forensic dark styling
├── sample_data/
│   ├── authentic_accident.jpg   # Sample baseline authentic image
│   ├── create_sample_data.py    # Script generating synthetic authentic and spliced test images
│   └── spliced_crime_scene.jpg  # Sample spliced image with compression anomalies
├── scripts/
│   └── verify_env.py            # Environment, PyTorch, and accelerator diagnostic script
├── tests/
│   ├── test_api_endpoints.py    # FastAPI endpoint integration and payload validation tests
│   ├── test_forensic_modules.py # Unit tests for metadata forensics and report generation
│   └── test_pipeline.py         # End-to-end multi-modal pipeline verification tests
├── .dockerignore
├── .gitignore
├── cli.py                       # Standalone CLI interface for terminal verification
├── docker-compose.yml           # Container orchestration configuration
├── Dockerfile                   # Production container image configuration
├── README.md                    # System documentation and architecture guide
└── requirements.txt             # Production and testing dependencies
```


---

## Getting Started

### Prerequisites
- **Python**: Version `3.10` or higher (`3.11` recommended)
- **Package Manager**: `pip`
- **Optional**: Docker and Docker Compose (for containerized execution)

### Installation & Environment Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Aditthan-07/Proof-Checking.git
   cd Proof-Checking
   ```

2. **Create and activate a virtual environment**:
   - **Linux / macOS**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```

3. **Install dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Verify environment and accelerator configuration**:
   ```bash
   python scripts/verify_env.py
   ```


### Configuration

The system uses a centralized configuration manager (`backend/config.py`) that can be tailored using environment variables:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `8000` | Application server port |
| `ELA_QUALITY` | `90` | Recompression quality factor for Error Level Analysis |
| `ELA_SCALE` | `20.0` | Multiplier scale factor for error residual amplification |
| `GRID_SIZE` | `8` | Dimension of spatial analysis blocks ($8 \times 8$) |
| `TAMPER_THRESHOLD` | `0.45` | Probability threshold for flagging image tampering |
| `INCONSISTENCY_THRESHOLD`| `0.40` | Threshold for flagging testimonial inconsistency |
| `AUTHENTIC_THRESHOLD` | `80.0` | Minimum score for `AUTHENTIC` status classification |
| `SUSPICIOUS_THRESHOLD` | `50.0` | Minimum score for `SUSPICIOUS` status classification |
| `DEFAULT_WEIGHT_IMAGE` | `0.5` | Default fusion weighting assigned to image modality |
| `DEFAULT_WEIGHT_TEXT` | `0.5` | Default fusion weighting assigned to text modality |
| `TEXT_MODEL_NAME` | `all-MiniLM-L6-v2` | SentenceTransformer model identifier |
| `CORS_ORIGINS` | `*` | Comma-separated list of permitted CORS origins |


### Running the Web Dashboard

1. **Start the FastAPI application**:
   ```bash
   uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
   ```

2. **Access the user interface**:
   Navigate to `http://localhost:8000` in your web browser.
   - **Interactive Case Presets**: Select one-click verification cases (`Case #101`, `Case #204`, `Case #309`) for rapid demonstrations.
   - **Custom Evidence Analysis**: Upload custom evidence files and enter witness/suspect statements to run live checks.
   - **Audit Export**: Click **Export Forensic Report** to download the verified report in JSON or Markdown format.

### Running with Docker

Run the entire application in an isolated container without local environment configuration:

- **Using Docker Compose**:
  ```bash
  docker-compose up --build
  ```

- **Using Docker CLI**:
  ```bash
  docker build -t proof-checking .
  docker run -d -p 8000:8000 --name proof_checking_app proof-checking
  ```
  The dashboard will be available at `http://localhost:8000`.


---

## Command-Line Interface (CLI)

The repository includes a standalone CLI tool (`cli.py`) for automated forensic processing, terminal inspections, and script integration:

```bash
python cli.py --image <PATH_TO_IMAGE> --statement "<STMT_1>" --statement "<STMT_2>" [OPTIONS]
```

### CLI Parameters

| Flag | Shorthand | Type | Description |
| :--- | :--- | :--- | :--- |
| `--image` | `-i` | String | Path to evidence image file (Required) |
| `--statement` | `-s` | String | Witness or suspect statement text (Required, min. 2) |
| `--weight-image` | `-wi` | Float | Relative weight for image analysis (Default: `0.5`) |
| `--weight-text` | `-wt` | Float | Relative weight for text analysis (Default: `0.5`) |
| `--case-name` | | String | Case identifier for report metadata (Default: `CLI Investigation Case`) |
| `--export` | `-o` | String | Destination file path to save forensic report (`.json` or `.md`) |

### Example CLI Execution

```bash
python cli.py \
  --image sample_data/spliced_crime_scene.jpg \
  --statement "I was never present at the parking structure on August 25th." \
  --statement "The suspect was clearly visible placing the green container near the parking column." \
  --case-name "Incident-2026-Case-401" \
  --export report_case_401.md
```


---

## API Reference

Interactive Swagger API documentation is available at `http://localhost:8000/docs` when the server is running.

| Method | Endpoint | Description | Payload Format |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Health status and readiness check | None |
| `GET` | `/api/presets` | Retrieves pre-packaged test cases with sample data | None |
| `POST` | `/api/verify` | Multi-modal verification endpoint | Multipart Form Data (`file`, `statements`, weights) |
| `POST` | `/api/verify-json` | Programmatic verification endpoint | Application JSON (`image_b64`, `statements`, weights) |
| `POST` | `/api/batch-verify` | Batch verification and triage analysis | Application JSON (List of forensic cases) |
| `POST` | `/api/export-report` | Generates certified case report | Application JSON (`verification_data`, format) |

---

## Testing & Quality Assurance

The repository includes a comprehensive test suite covering unit logic, integration pipelines, and API schemas:

```bash
# 1. Environment & accelerator validation
python scripts/verify_env.py

# 2. Forensic module unit tests (metadata forensics & report generation)
python tests/test_forensic_modules.py

# 3. End-to-end multi-modal pipeline tests
python tests/test_pipeline.py

# 4. FastAPI endpoint integration tests
python tests/test_api_endpoints.py

# 5. CLI sanity check
python cli.py --help

# 6. Full automated pytest run
python -m pytest tests -v
```


---

## License

This project is open-source and distributed under the MIT License.
