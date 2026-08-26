# Proof Checking in Deep Learning: Digital Forensics Evidence Verification

A modular digital forensics web application that verifies the authenticity of digital evidence by fusing **Image Forgery Detection** and **Text Statement Consistency Checking** into a single weighted **Authenticity Score (0–100%)** with plain-English diagnostic explanations.

---

## 🌟 Architecture & Key Features

```
                               ┌────────────────────────────────┐
                               │     Uploaded Evidence Input    │
                               └──────────────┬─────────────────┘
                                              │
                       ┌──────────────────────┴──────────────────────┐
                       │                                             │
                       ▼                                             ▼
       ┌───────────────────────────────┐             ┌───────────────────────────────┐
       │   Modality 1: Image Forgery   │             │  Modality 2: Text Consistency │
       ├───────────────────────────────┤             ├───────────────────────────────┤
       │ • Error Level Analysis (ELA)  │             │ • SentenceTransformers Model  │
       │ • PyTorch ResNet18 Classifier │             │   (all-MiniLM-L6-v2)          │
       │ • Compression Residual Map    │             │ • Cosine Similarity Matrix    │
       └──────────────┬────────────────┘             └──────────────┬────────────────┘
                      │                                             │
                      │  P_tamper (0-1)              S_inconsist (0-1)
                      └──────────────────────┬──────────────────────┘
                                             ▼
                              ┌──────────────────────────────┐
                              │     Forensic Fusion Engine   │
                              ├──────────────────────────────┤
                              │ • Weighted Risk Score        │
                              │ • Authenticity Gauge (0-100%)│
                              │ • Plain-English Audit Report │
                              └──────────────────────────────┘
```

### Modality 1: Image Forgery Detection (`backend/image_model.py`)
- **Error Level Analysis (ELA)**: Re-compresses the image at 90% JPEG quality and measures absolute pixel difference residuals. Modified or spliced image regions from different compression histories produce intense, localized brightness anomalies.
- **PyTorch ResNet18 CNN**: Evaluates ELA feature maps and residual variance to output a tamper probability ($0.0 - 1.0$) and base64-encoded visual heatmap for the frontend display.

### Modality 2: Text Statement Consistency Check (`backend/text_model.py`)
- **Sentence Transformer Embeddings**: Uses `sentence-transformers` (`all-MiniLM-L6-v2`) to encode 2 or more suspect/witness statements into dense vector representations.
- **Cross-Consistency Analysis**: Computes pairwise cosine similarity matrices and detects direct negation contradictions. Low semantic similarity flags inconsistent or contradictory testimony.

### Multi-Modal Fusion Engine (`backend/fusion.py`)
- **Weighted Fusion**: Fuses image tamper probability ($P_{tamper}$) and text inconsistency score ($S_{text}$) into an **Authenticity Score**:
  $$\text{Authenticity Score} = \max(0, (1.0 - (w_{img} \cdot P_{tamper} + w_{txt} \cdot S_{text})) \times 100\%)$$
- **Audit Findings Generator**: Produces plain-English forensic findings detailing which modality triggered alerts and providing clear investigator action recommendations.

---

## 📁 Modular File Structure

```
proof_checking_deep_learning/
├── backend/
│   ├── image_model.py   # ELA pre-processing + PyTorch ResNet18 CNN detector
│   ├── text_model.py    # SentenceTransformers semantic similarity & contradiction engine
│   ├── fusion.py        # Weighted fusion algorithm & plain-English report generator
│   └── app.py           # FastAPI REST backend & preset endpoints
├── frontend/
│   ├── index.html       # Digital forensics dashboard UI
│   ├── style.css        # Cyber forensics dark-mode styling
│   └── app.js           # Client-side form handler, ELA visualizer & animated gauge
├── sample_data/
│   ├── create_sample_data.py  # Script generating synthetic authentic & spliced test images
│   ├── authentic_accident.jpg # Verified test image
│   └── spliced_crime_scene.jpg # Spliced Photoshop test image
├── requirements.txt     # Complete Python dependencies
└── README.md            # Execution & architecture guide
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure Python 3.10+ is installed on your system.

### 2. Setup Virtual Environment
Open terminal in the project directory:

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Generate Sample Demo Data
```bash
python sample_data/create_sample_data.py
```

### 5. Launch the Web Application
```bash
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
```

### 6. Access the Dashboard
Open your web browser and navigate to:
**`http://localhost:8000`**

- Click any of the **Quick Demo Case Presets** at the top (`Case #101`, `Case #204`, or `Case #309`) for instant one-click evidence verification during presentations.
- Upload your own custom images and enter suspect statements to test live proof checking!
