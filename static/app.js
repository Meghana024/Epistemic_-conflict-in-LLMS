// App Controller - ECAD Web Dashboard

let activeMode = 'simulation';
let activeData = null;
let currentPathFilter = 'all';

document.addEventListener("DOMContentLoaded", () => {
    loadSamples();
    setupEventListeners();
});

// Load the pre-calculated StrategyQA questions
async function loadSamples() {
    try {
        const res = await fetch("/api/samples");
        if (!res.ok) throw new Error("Failed to load sample database");
        const samples = await res.json();
        
        const select = document.getElementById("sample-select");
        samples.forEach(sample => {
            const opt = document.createElement("option");
            opt.value = sample.id;
            opt.innerText = `${sample.question} (Ground Truth: ${sample.answer.toUpperCase()})`;
            select.appendChild(opt);
        });
        addLog("Loaded StrategyQA sample database successfully.", "system");
    } catch (err) {
        addLog(`Error loading samples: ${err.message}`, "error");
        document.getElementById("backend-status").innerText = "Connection Error";
        document.getElementById("backend-status").previousElementSibling.className = "status-indicator offline";
    }
}

function setupEventListeners() {
    // Dropdown select
    document.getElementById("sample-select").addEventListener("change", (e) => {
        const sampleId = e.target.value;
        if (sampleId) {
            loadSampleData(sampleId);
        }
    });

    // Run pipeline button
    document.getElementById("run-btn").addEventListener("click", () => {
        runAnalysis();
    });
}

// Write line entries into the pipeline log panel
function addLog(message, type = "info") {
    const logBox = document.getElementById("pipeline-logs");
    const entry = document.createElement("div");
    entry.className = `log-entry ${type}`;
    const timestamp = new Date().toLocaleTimeString();
    entry.innerText = `[${timestamp}] ${message}`;
    logBox.appendChild(entry);
    logBox.scrollTop = logBox.scrollHeight;
}

function clearLogs() {
    document.getElementById("pipeline-logs").innerHTML = "";
}

// Simulate step-by-step pipeline logging
function simulatePipelineLogs(callback) {
    const steps = [
        { msg: "Initializing pipeline...", type: "system", delay: 100 },
        { msg: "Generating 4 prompt variants from input query...", type: "info", delay: 400 },
        { msg: "Generating 12 reasoning paths (temperatures: [0.8, 1.0, 1.2])...", type: "info", delay: 700 },
        { msg: "Evaluating tokens with Qwen-2.5-3B-Instruct model...", type: "info", delay: 1000 },
        { msg: "Extracting candidate answers (Yes/No verdicts)...", type: "info", delay: 1300 },
        { msg: "Generating sentence embeddings (Sentence-Transformers/all-mpnet-base-v2)...", type: "info", delay: 1600 },
        { msg: "Calculating cosine similarity matrix...", type: "info", delay: 1800 },
        { msg: "Calculating pairwise contradiction scores (BART-Large-MNLI)...", type: "info", delay: 2000 },
        { msg: "Constructing reasoning path network graph (threshold > 0.5)...", type: "info", delay: 2200 },
        { msg: "Calculating PageRank centrality scores & selecting consensus Anchor...", type: "info", delay: 2400 },
        { msg: "Calculating Drift metrics, Energy states, and Stability scores...", type: "info", delay: 2600 },
        { msg: "Running Spectral Clustering (n=3 clusters) to isolate variance...", type: "info", delay: 2800 },
        { msg: "Locating highest stability cluster and selecting best path...", type: "success", delay: 3000 },
        { msg: "ECAD pipeline analysis completed successfully!", type: "success", delay: 3100 }
    ];

    clearLogs();
    
    steps.forEach(step => {
        setTimeout(() => {
            addLog(step.msg, step.type);
            if (step.delay === 3100) {
                callback();
            }
        }, step.delay);
    });
}

// Load pre-calculated sample question data
async function loadSampleData(sampleId) {
    // Show loader on selection
    const runBtn = document.getElementById("run-btn");
    const loader = runBtn.querySelector(".btn-loader");
    const btnText = runBtn.querySelector(".btn-text");
    
    loader.classList.remove("hidden");
    btnText.innerText = "Generating...";
    runBtn.disabled = true;

    simulatePipelineLogs(async () => {
        try {
            const res = await fetch(`/api/sample/${sampleId}`);
            if (!res.ok) throw new Error("Failed to load sample details");
            activeData = await res.json();
            
            // Sync question input box
            document.getElementById("question-input").value = activeData.question;
            
            renderDashboard();
            
            loader.classList.add("hidden");
            btnText.innerText = "Run ECAD Pipeline";
            runBtn.disabled = false;
        } catch (err) {
            console.error("Error loading sample:", err);
            addLog(`Error loading sample: ${err.message} (Stack: ${err.stack})`, "error");
            if (loader) loader.classList.add("hidden");
            if (btnText) btnText.innerText = "Run ECAD Pipeline";
            if (runBtn) runBtn.disabled = false;
        }
    });
}

async function runAnalysis() {
    const question = document.getElementById("question-input").value.trim();
    const temp = parseFloat(document.getElementById("temp-slider").value);
    
    if (!question) {
        addLog("Error: Please enter a valid question or load a sample.", "error");
        alert("Please enter a question to analyze!");
        return;
    }

    const runBtn = document.getElementById("run-btn");
    const loader = runBtn.querySelector(".btn-loader");
    const btnText = runBtn.querySelector(".btn-text");
    
    loader.classList.remove("hidden");
    btnText.innerText = "Running Simulation...";
    runBtn.disabled = true;
    
    simulatePipelineLogs(async () => {
        try {
            const response = await fetch("/api/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question, mode: activeMode, temperature: temp })
            });
            
            if (!response.ok) {
                const errDetail = await response.json();
                throw new Error(errDetail.detail || "Analysis request failed");
            }
            
            activeData = await response.json();
            renderDashboard();
        } catch (err) {
            console.error("Analysis failed:", err);
            addLog(`Analysis failed: ${err.message} (Stack: ${err.stack})`, "error");
            alert(`Analysis failed: ${err.message}`);
        } finally {
            if (loader) loader.classList.add("hidden");
            if (btnText) btnText.innerText = "Run ECAD Pipeline";
            if (runBtn) runBtn.disabled = false;
        }
    });
}

// Render all components of the dashboard
function renderDashboard() {
    if (!activeData) return;
    
    // Hide hero section, reveal dashboard cards
    document.getElementById("hero-screen").classList.add("hidden");
    document.getElementById("prediction-card").classList.remove("hidden");
    document.getElementById("metrics-card").classList.remove("hidden");
    document.getElementById("visuals-card").classList.remove("hidden");
    
    // 1. Render Prediction Banner
    document.getElementById("result-question").innerText = activeData.question;
    const answerBadge = document.getElementById("predicted-answer");
    answerBadge.innerText = activeData.answer;
    answerBadge.className = `answer-badge ${activeData.answer.toLowerCase()}`;
    
    const confidencePct = Math.round(activeData.stability * 100);
    document.getElementById("confidence-percentage").innerText = `${confidencePct}%`;
    document.getElementById("confidence-bar").style.width = `${confidencePct}%`;
    
    // 2. Render Metrics Cards
    document.getElementById("metric-stability").innerText = activeData.stability.toFixed(3);
    document.getElementById("bar-stability").style.width = `${Math.min(activeData.stability * 100, 100)}%`;
    
    document.getElementById("metric-conflict").innerText = activeData.conflict.toFixed(3);
    document.getElementById("bar-conflict").style.width = `${Math.min(activeData.conflict * 100, 100)}%`;
    
    document.getElementById("metric-drift").innerText = activeData.drift.toFixed(3);
    document.getElementById("bar-drift").style.width = `${Math.min(activeData.drift * 100, 100)}%`;
    
    document.getElementById("metric-energy").innerText = activeData.energy.toFixed(3);
    // Energy can be negative, normalize it for the progress bar
    const normEnergy = Math.max(0, (activeData.energy + 0.5) * 100);
    document.getElementById("bar-energy").style.width = `${Math.min(normEnergy, 100)}%`;
    
    try {
        drawHeatmaps();
    } catch (e) {
        console.error("Heatmap rendering failed:", e);
    }
    
    try {
        drawPathCards();
    } catch (e) {
        console.error("Path cards rendering failed:", e);
    }
}

// Tab switcher logic
function switchTab(tabId) {
    // Update active tab button classes
    const tabBtns = document.querySelectorAll(".tab-btn");
    tabBtns.forEach(btn => {
        const text = btn.innerText.toLowerCase();
        if (tabId === 'heatmap-tab' && text.includes('heatmaps')) btn.classList.add('active');
        else if (tabId === 'paths-tab' && text.includes('path analysis')) btn.classList.add('active');
        else btn.classList.remove('active');
    });

    // Update active tab panel classes
    const tabPanels = document.querySelectorAll(".tab-panel");
    tabPanels.forEach(panel => {
        panel.classList.toggle("active", panel.id === tabId);
    });
}



// ----------------------------------------------------
// TAB 2: HEATMAPS RENDER (CUSTOM DOM MATRIX GRIDS)
// ----------------------------------------------------
function drawHeatmaps() {
    const simRoot = document.getElementById("similarity-grid-root");
    const confRoot = document.getElementById("conflict-grid-root");
    const simTopLabels = document.getElementById("sim-labels-top");
    const simLeftLabels = document.getElementById("sim-labels-left");
    const confTopLabels = document.getElementById("conf-labels-top");
    const confLeftLabels = document.getElementById("conf-labels-left");
    
    // Clear elements
    simRoot.innerHTML = "";
    confRoot.innerHTML = "";
    simTopLabels.innerHTML = "";
    simLeftLabels.innerHTML = "";
    confTopLabels.innerHTML = "";
    confLeftLabels.innerHTML = "";
    
    const n = activeData.paths.length;
    
    // Create matrix labels (0 to 11)
    for (let i = 0; i < n; i++) {
        const topLabelSim = document.createElement("div");
        topLabelSim.className = "grid-label";
        topLabelSim.innerText = i + 1;
        simTopLabels.appendChild(topLabelSim);
        
        const leftLabelSim = document.createElement("div");
        leftLabelSim.className = "grid-label";
        leftLabelSim.innerText = i + 1;
        simLeftLabels.appendChild(leftLabelSim);
        
        const topLabelConf = document.createElement("div");
        topLabelConf.className = "grid-label";
        topLabelConf.innerText = i + 1;
        confTopLabels.appendChild(topLabelConf);
        
        const leftLabelConf = document.createElement("div");
        leftLabelConf.className = "grid-label";
        leftLabelConf.innerText = i + 1;
        confLeftLabels.appendChild(leftLabelConf);
    }
    
    const cellInspector = document.getElementById("cell-detail-inspector");
    cellInspector.innerText = "Hover over a matrix cell to view details.";

    // Render cells
    for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
            // Similarity cell (Cyan hues)
            const simVal = activeData.similarity_matrix[i][j];
            const simCell = document.createElement("div");
            simCell.className = "grid-cell";
            // Map value 0..1 to opacity or HSL lightness (e.g. 10% to 75% opacity)
            simCell.style.backgroundColor = `rgba(0, 242, 254, ${0.1 + simVal * 0.85})`;
            
            simCell.addEventListener("mouseenter", () => {
                cellInspector.innerHTML = `<strong>Similarity (Paths ${i+1} ↔ ${j+1}):</strong> ${simVal.toFixed(4)}<br/><span style="font-size:10px; color:#aaa;">Higher values represent close semantic alignment.</span>`;
            });
            simCell.addEventListener("click", () => {
                switchTab("paths-tab");
                const card = document.getElementById(`path-card-${i}`);
                if (card) card.scrollIntoView({ behavior: 'smooth', block: 'center' });
            });
            simRoot.appendChild(simCell);
            
            // Contradiction cell (Red hues)
            const confVal = activeData.conflict_matrix[i][j];
            const confCell = document.createElement("div");
            confCell.className = "grid-cell";
            confCell.style.backgroundColor = `rgba(255, 71, 87, ${0.05 + confVal * 0.9})`;
            
            confCell.addEventListener("mouseenter", () => {
                cellInspector.innerHTML = `<strong>Contradiction (Paths ${i+1} ↔ ${j+1}):</strong> ${confVal.toFixed(4)}<br/><span style="font-size:10px; color:#aaa;">Higher values represent logical contradiction or negation.</span>`;
            });
            confCell.addEventListener("click", () => {
                switchTab("paths-tab");
                const card = document.getElementById(`path-card-${i}`);
                if (card) card.scrollIntoView({ behavior: 'smooth', block: 'center' });
            });
            confRoot.appendChild(confCell);
        }
    }
}

// ----------------------------------------------------
// TAB 3: PATH CARDS LISTING & FILTERING
// ----------------------------------------------------
function drawPathCards() {
    const root = document.getElementById("paths-cards-root");
    root.innerHTML = "";
    currentPathFilter = 'all';
    
    // Sync tab action button active states
    updateFilterBtnClasses();

    activeData.paths.forEach((path, idx) => {
        createPathCard(path, idx);
    });
}

function updateFilterBtnClasses() {
    const filterBtns = document.querySelectorAll(".filter-btn");
    filterBtns.forEach(btn => {
        const btnId = btn.getAttribute("onclick");
        const matchStr = `filterPaths('${currentPathFilter}')`;
        btn.classList.toggle("active", btnId && btnId.includes(matchStr));
    });
}

function createPathCard(path, idx) {
    const root = document.getElementById("paths-cards-root");
    const clusterId = activeData.cluster_labels[idx];
    const isAnchor = (idx === activeData.anchor_idx);
    const isBest = (idx === activeData.best_path_idx);
    
    const stability = activeData.stability_scores[idx];
    const drift = activeData.drift_scores[idx];
    const pagerank = activeData.pagerank_scores[idx.toString()] || 0.0;
    
    // Extract Yes/No answer value from path string
    const match = path.match(/answer\s*:\s*(yes|no)/i);
    const pathAnswer = match ? match[1].toUpperCase() : "UNKNOWN";
    const ansClass = pathAnswer === "YES" ? "yes" : (pathAnswer === "NO" ? "no" : "");
    
    const card = document.createElement("div");
    card.className = `path-detail-card path-cluster-${clusterId}`;
    card.id = `path-card-${idx}`;
    
    if (isBest) card.classList.add("best-path");
    else if (isAnchor) card.classList.add("anchor-path");
    
    let badgeHtml = "";
    if (isBest) badgeHtml += `<span class="path-special-badge best">Selected Best Path</span>`;
    if (isAnchor) badgeHtml += `<span class="path-special-badge anchor">Consensus Anchor</span>`;
    
    card.innerHTML = `
        <div class="path-card-header">
            <div class="path-title">
                Path ${idx + 1}
                ${badgeHtml}
            </div>
            <div class="path-card-badges">
                <span class="card-badge">Cluster ${clusterId}</span>
                <span class="card-badge">Stability: ${stability.toFixed(3)}</span>
                <span class="card-badge">PageRank: ${pagerank.toFixed(4)}</span>
                <span class="card-badge">Drift: ${drift.toFixed(3)}</span>
            </div>
        </div>
        <div class="path-card-body">${path}</div>
        <div class="path-card-footer">
            Answer Verdict: <span class="answer-indicator ${ansClass}">${pathAnswer}</span>
        </div>
    `;
    
    root.appendChild(card);
}

// Filter the paths listing according to cluster selection
function filterPaths(filterType) {
    currentPathFilter = filterType;
    updateFilterBtnClasses();
    
    const cards = document.querySelectorAll(".path-detail-card");
    cards.forEach(card => {
        if (filterType === 'all') {
            card.style.display = "flex";
        } else {
            const clusterNum = filterType.replace("cluster-", "");
            card.style.display = card.className.includes(`path-cluster-${clusterNum}`) ? "flex" : "none";
        }
    });
}
