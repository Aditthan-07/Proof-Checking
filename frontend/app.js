let currentPresetB64 = null;
let currentPresetFilename = null;

document.addEventListener('DOMContentLoaded', () => {
    checkHealth();
    setupDropzone();
});

async function checkHealth() {
    try {
        const res = await fetch('/api/health');
        if (res.ok) {
            document.getElementById('statusDot').className = 'status-dot online';
            document.getElementById('statusText').innerText = 'System Ready';
        }
    } catch (e) {
        document.getElementById('statusDot').className = 'status-dot offline';
        document.getElementById('statusText').innerText = 'Backend Standby';
    }
}

/* Preset Loading */
async function loadPreset(presetId) {
    try {
        const res = await fetch('/api/presets');
        const data = await res.json();
        const preset = data.presets.find(p => p.id === presetId);
        
        if (!preset) return;

        // 1. Set Image
        if (preset.image_b64) {
            currentPresetB64 = preset.image_b64;
            currentPresetFilename = preset.image_filename;
            showImagePreview(preset.image_b64);
        }

        // 2. Set Statements
        const container = document.getElementById('statementsContainer');
        container.innerHTML = '';
        preset.statements.forEach((stmt, idx) => {
            addStatementField(stmt);
        });

        // 3. Auto-submit preset for immediate verification
        submitEvidence();
    } catch (e) {
        console.error("Error loading preset:", e);
    }
}

/* Dropzone & File Select */
function setupDropzone() {
    const dropzone = document.getElementById('dropzone');

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove('dragover');
        }, false);
    });

    dropzone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            document.getElementById('imageInput').files = files;
            handleFileSelect({ target: { files: files } });
        }
    });
}

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    currentPresetB64 = null;
    currentPresetFilename = null;

    const reader = new FileReader();
    reader.onload = (e) => {
        showImagePreview(e.target.result);
    };
    reader.readAsDataURL(file);
}

function showImagePreview(src) {
    document.getElementById('imagePreview').src = src;
    document.getElementById('dropzoneContent').style.display = 'none';
    document.getElementById('imagePreviewBox').style.display = 'block';
}

function clearImage(event) {
    if (event) event.stopPropagation();
    document.getElementById('imageInput').value = '';
    document.getElementById('imagePreview').src = '';
    document.getElementById('dropzoneContent').style.display = 'block';
    document.getElementById('imagePreviewBox').style.display = 'none';
    currentPresetB64 = null;
    currentPresetFilename = null;
}

/* Dynamic Statements */
function addStatementField(value = '') {
    const container = document.getElementById('statementsContainer');
    const count = container.children.length + 1;

    const item = document.createElement('div');
    item.className = 'statement-item';
    item.innerHTML = `
        <span class="statement-num">#${count}</span>
        <textarea class="statement-input" rows="2" placeholder="Enter Statement ${count}..." required>${value}</textarea>
    `;
    container.appendChild(item);
}

/* Fusion Weight Slider */
function toggleFusionConfig() {
    const body = document.getElementById('configBody');
    body.style.display = body.style.display === 'none' ? 'block' : 'none';
}

function updateWeights(val) {
    const imgW = parseFloat(val).toFixed(2);
    const txtW = (1.0 - imgW).toFixed(2);
    document.getElementById('imgWeightVal').innerText = imgW;
    document.getElementById('weightSummary').innerText = `Image: ${Math.round(imgW*100)}% | Text: ${Math.round(txtW*100)}%`;
}

/* Submission Handler */
function handleFormSubmit(event) {
    event.preventDefault();
    submitEvidence();
}

async function submitEvidence() {
    const btn = document.getElementById('verifyBtn');
    const spinner = document.getElementById('btnSpinner');
    const btnText = btn.querySelector('.btn-text');

    btn.disabled = true;
    spinner.style.display = 'block';
    btnText.innerText = 'ANALYZING EVIDENCE...';

    try {
        const formData = new FormData();
        
        // Handle Image
        const fileInput = document.getElementById('imageInput');
        if (fileInput.files.length > 0) {
            formData.append('file', fileInput.files[0]);
        } else if (currentPresetB64) {
            formData.append('image_b64', currentPresetB64);
        } else {
            alert('Please select or upload an evidence image.');
            resetBtn();
            return;
        }

        // Handle Statements
        const textareas = document.querySelectorAll('.statement-input');
        const statements = Array.from(textareas).map(t => t.value.trim()).filter(t => t.length > 0);

        if (statements.length < 2) {
            alert('Please provide at least 2 suspect statements for consistency checking.');
            resetBtn();
            return;
        }

        formData.append('statements', JSON.stringify(statements));

        // Handle Weights
        const imgWeight = parseFloat(document.getElementById('imgWeightSlider').value);
        formData.append('weight_image', imgWeight);
        formData.append('weight_text', 1.0 - imgWeight);

        // Fetch API
        const response = await fetch('/api/verify', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.detail || 'Verification analysis failed.');
        }

        const data = await response.json();
        renderResults(data);

    } catch (err) {
        alert(`Verification Error: ${err.message}`);
    } finally {
        resetBtn();
    }

    function resetBtn() {
        btn.disabled = false;
        spinner.style.display = 'none';
        btnText.innerText = 'VERIFY EVIDENCE INTEGRITY';
    }
}

/* Render Analysis Results */
function renderResults(data) {
    document.getElementById('emptyResults').style.display = 'none';
    document.getElementById('resultsContent').style.display = 'block';

    const score = data.authenticity_score;
    const status = data.status;
    const color = data.status_color;

    // 1. Update Gauge & Score
    const gaugeFill = document.getElementById('gaugeFill');
    const circumference = 326.72; // 2 * PI * 52
    const offset = circumference - (score / 100) * circumference;
    gaugeFill.style.strokeDashoffset = offset;
    gaugeFill.style.stroke = color;

    document.getElementById('scoreNumber').innerText = `${Math.round(score)}%`;
    document.getElementById('scoreNumber').style.color = color;

    // Status Badge
    const badge = document.getElementById('statusBadge');
    badge.innerText = status;
    badge.style.backgroundColor = `${color}25`;
    badge.style.color = color;

    document.getElementById('verdictTitle').innerText = data.verdict_title;
    document.getElementById('executiveSummary').innerText = data.explanation.summary;

    // 2. Risk Bars
    const imgRisk = data.modality_breakdown.image_tamper_risk_pct;
    const txtRisk = data.modality_breakdown.text_inconsistency_risk_pct;

    document.getElementById('imgRiskVal').innerText = `${imgRisk}%`;
    document.getElementById('imgRiskBar').style.width = `${imgRisk}%`;
    
    document.getElementById('txtRiskVal').innerText = `${txtRisk}%`;
    document.getElementById('txtRiskBar').style.width = `${txtRisk}%`;

    // 3. Image ELA Forensics Tab
    const imgForensics = data.image_forensics;
    const previewSrc = document.getElementById('imagePreview').src || currentPresetB64;
    document.getElementById('elaOriginalImg').src = previewSrc;
    document.getElementById('elaHeatmapImg').src = imgForensics.ela_image_b64;

    const metrics = imgForensics.ela_metrics || {};
    document.getElementById('mVariance').innerText = metrics.residual_variance ?? '-';
    document.getElementById('mMaxRes').innerText = metrics.max_residual ?? '-';
    document.getElementById('mAnomalyPct').innerText = metrics.anomaly_area_pct ? `${metrics.anomaly_area_pct}%` : '-';

    // 4. Pairwise Statement Matrix Tab
    const pairwiseList = document.getElementById('pairwiseList');
    pairwiseList.innerHTML = '';

    const textForensics = data.text_forensics;
    (textForensics.pairwise_analysis || []).forEach(pair => {
        const pCard = document.createElement('div');
        pCard.className = 'pair-card';
        const simPct = Math.round(pair.similarity_score * 100);
        
        let simColor = 'var(--emerald)';
        if (simPct < 50) simColor = 'var(--coral)';
        else if (simPct < 75) simColor = 'var(--amber)';

        pCard.innerHTML = `
            <div class="pair-header">
                <span class="pair-tag">Statement #${pair.pair[0]} ↔ Statement #${pair.pair[1]}</span>
                <span class="sim-score" style="color: ${simColor};">${simPct}% Semantic Match (${pair.status})</span>
            </div>
            <div class="pair-quotes">
                <p><strong>#${pair.pair[0]}:</strong> "${pair.statement_1}"</p>
                <p><strong>#${pair.pair[1]}:</strong> "${pair.statement_2}"</p>
            </div>
        `;
        pairwiseList.appendChild(pCard);
    });

    // 5. Audit Report
    const explanation = data.explanation;
    document.getElementById('primaryFlagTag').innerText = explanation.primary_flag;

    const findingsList = document.getElementById('findingsList');
    findingsList.innerHTML = '';
    (explanation.findings_bullet_points || []).forEach(point => {
        const li = document.createElement('li');
        li.innerText = point;
        findingsList.appendChild(li);
    });

    document.getElementById('recText').innerText = explanation.recommendation;

    // Scroll smoothly to results on mobile
    if (window.innerWidth < 768) {
        document.getElementById('resultsContent').scrollIntoView({ behavior: 'smooth' });
    }
}

/* Tab Switcher */
function switchTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));

    document.getElementById(tabId).classList.add('active');
    event.target.classList.add('active');
}
