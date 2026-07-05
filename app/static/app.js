/* ═══════════════════════════════════════════════════════════════
   HireMind — Application Logic
   ═══════════════════════════════════════════════════════════════ */

// ─── DOM References ──────────────────────────────────────────
const form = document.getElementById("analysis-form");
const fileInput = document.getElementById("cv-file");
const fileName = document.getElementById("file-name");
const jobDescription = document.getElementById("job-description");
const analyzeButton = document.getElementById("analyze-button");
const results = document.getElementById("results");
const emptyState = document.getElementById("empty-state");
const loadingSkeleton = document.getElementById("loading-skeleton");
const errorBox = document.getElementById("error-box");
const fitScore = document.getElementById("fit-score");
const confidence = document.getElementById("confidence");
const summary = document.getElementById("summary");
const breakdownList = document.getElementById("breakdown-list");
const matchingSkills = document.getElementById("matching-skills");
const missingSkills = document.getElementById("missing-skills");
const evidenceList = document.getElementById("evidence-list");
const profileNotes = document.getElementById("profile-notes");
const dropzone = document.querySelector(".dropzone");

// Catchy Feature Elements
const simulatorPanel = document.getElementById("simulator-panel");
const simulatorChips = document.getElementById("simulator-chips");
const resetSimulationBtn = document.getElementById("reset-simulation");
const themeToggleBtn = document.getElementById("theme-toggle");
const verdictBanner = document.getElementById("verdict-banner");
const verdictIcon = document.getElementById("verdict-icon");
const verdictText = document.getElementById("verdict-text");

let originalReport = null;
let simulatedAddedSkills = [];

// ─── Theme Toggle ────────────────────────────────────────────
if (localStorage.getItem("theme") === "dark") {
  document.body.classList.add("dark-theme");
  if (themeToggleBtn) themeToggleBtn.textContent = "☀️";
}

if (themeToggleBtn) {
  themeToggleBtn.addEventListener("click", () => {
    const isDark = document.body.classList.toggle("dark-theme");
    localStorage.setItem("theme", isDark ? "dark" : "light");
    themeToggleBtn.textContent = isDark ? "☀️" : "🌙";
  });
}

// ─── File Upload ─────────────────────────────────────────────
fileInput.addEventListener("change", () => {
  fileName.textContent = fileInput.files.length
    ? fileInput.files[0].name
    : "No file selected";
});

["dragenter", "dragover"].forEach((ev) => {
  dropzone.addEventListener(ev, (e) => {
    e.preventDefault();
    e.stopPropagation();
    dropzone.classList.add("dragover");
  }, false);
});

["dragleave", "dragend", "drop"].forEach((ev) => {
  dropzone.addEventListener(ev, (e) => {
    e.preventDefault();
    e.stopPropagation();
    dropzone.classList.remove("dragover");
  }, false);
});

dropzone.addEventListener("drop", (e) => {
  const files = e.dataTransfer.files;
  if (files.length) {
    fileInput.files = files;
    fileInput.dispatchEvent(new Event("change"));
  }
}, false);

// ─── Form Submit ─────────────────────────────────────────────
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();

  const file = fileInput.files[0];
  if (!file) {
    showError("Please upload a PDF or DOCX file.");
    return;
  }

  if (!jobDescription.value.trim()) {
    showError("Please paste a job description before analyzing.");
    return;
  }

  setLoading(true);

  const payload = new FormData();
  payload.append("file", file);
  payload.append("job_description", jobDescription.value);

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      body: payload,
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Analysis failed.");
    }

    renderReport(data);
  } catch (error) {
    showError(error.message || String(error));
  } finally {
    setLoading(false);
  }
});

// ─── Score UI ────────────────────────────────────────────────
function updateScoreUI(score) {
  const scoreCard = document.querySelector(".score-card");
  const ringFill = document.getElementById("score-ring-fill");

  let categoryClass = "score-rose";
  if (score >= 90) categoryClass = "score-emerald";
  else if (score >= 75) categoryClass = "score-teal";
  else if (score >= 60) categoryClass = "score-blue";
  else if (score >= 40) categoryClass = "score-amber";

  scoreCard.classList.remove("score-rose", "score-amber", "score-blue", "score-teal", "score-emerald");
  scoreCard.classList.add(categoryClass);

  // Animate SVG ring
  const circumference = 327;
  const offset = circumference - (circumference * score) / 100;
  if (ringFill) {
    ringFill.style.strokeDashoffset = circumference;
    ringFill.getBoundingClientRect(); // force reflow
    ringFill.style.strokeDashoffset = offset;
  }

  // Count-up animation
  let currentVal = 0;
  const duration = 900;
  const startTime = performance.now();

  function countUp(timestamp) {
    const elapsed = timestamp - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const easeProgress = 1 - Math.pow(1 - progress, 3);
    currentVal = Math.floor(easeProgress * score);
    fitScore.textContent = currentVal;
    if (progress < 1) {
      requestAnimationFrame(countUp);
    } else {
      fitScore.textContent = score;
    }
  }

  requestAnimationFrame(countUp);
}

// ─── Render Report ───────────────────────────────────────────
function renderReport(report) {
  emptyState.classList.add("hidden");
  results.classList.remove("hidden");

  originalReport = report;
  simulatedAddedSkills = [];
  document.getElementById("simulator-feedback").classList.add("hidden");

  // Verdict
  renderVerdict(report.verdict, report.fit_score);

  // Score
  updateScoreUI(report.fit_score);
  confidence.textContent = `${capitalize(report.score_breakdown.confidence)} confidence`;
  summary.textContent = report.summary;

  // Breakdown with progress bars
  renderBreakdown(report.score_breakdown.components);

  // Strengths
  renderInsightPanel("strengths-panel", "strengths-list", report.strengths, "💪");

  // Skills
  renderChips(matchingSkills, report.matching_skills, false);
  renderChips(missingSkills, report.missing_skills, true);

  // Skill Gap Analysis
  renderSkillGaps(report.skill_gap_analysis);

  // Evidence
  renderEvidence(report.evidence);

  // Notes
  renderNotes(report);

  // ATS Guard
  updateATSStatus(report);

  // Confetti for 90+
  if (report.fit_score >= 90) {
    fireConfetti();
  }

  // Interactive chips
  setupInteractiveChips();

  // Simulator
  setupSimulator(report);

  // Recommendations
  renderInsightPanel("recommendations-panel", "recommendations-list", report.recommendations, "📋");

  // Tips
  renderInsightPanel("tips-panel", "tips-list", report.improvement_tips, "💡");

  // Scroll to results
  setTimeout(() => {
    verdictBanner.scrollIntoView({ behavior: "smooth", block: "start" });
  }, 200);
}

// ─── Verdict Banner ──────────────────────────────────────────
function renderVerdict(verdict, score) {
  verdictBanner.className = "verdict-banner";

  const map = {
    "Strong Fit":      { icon: "✓", cls: "verdict-strong" },
    "Good Fit":        { icon: "◉", cls: "verdict-good" },
    "Potential Fit":   { icon: "◎", cls: "verdict-potential" },
    "Weak Fit":        { icon: "△", cls: "verdict-weak" },
    "Not Recommended": { icon: "✗", cls: "verdict-not-recommended" },
  };

  const config = map[verdict] || map["Potential Fit"];
  verdictBanner.classList.add(config.cls);
  verdictIcon.textContent = config.icon;
  verdictText.textContent = `${verdict} — ${score}/100`;
}

// ─── Breakdown with Progress Bars ────────────────────────────
function renderBreakdown(components) {
  breakdownList.innerHTML = "";
  components.forEach((comp) => {
    const pct = Math.round((comp.points / comp.maximum) * 100);
    const item = document.createElement("div");
    item.className = "breakdown-item";
    item.innerHTML = `
      <div class="breakdown-head">
        <span>${escapeHtml(comp.name)}</span>
        <span class="points">${comp.points}/${comp.maximum}</span>
      </div>
      <div class="progress-track">
        <div class="progress-fill" data-width="${pct}"></div>
      </div>
      <p>${escapeHtml(comp.note)}</p>
    `;
    breakdownList.appendChild(item);
  });

  // Animate progress bars after a short delay
  requestAnimationFrame(() => {
    document.querySelectorAll(".progress-fill").forEach((bar) => {
      bar.style.width = bar.dataset.width + "%";
    });
  });
}

// ─── Insight Panels (Strengths, Recommendations, Tips) ──────
function renderInsightPanel(panelId, listId, items, defaultIcon) {
  const panel = document.getElementById(panelId);
  const list = document.getElementById(listId);

  if (!items || items.length === 0) {
    panel.classList.add("hidden");
    return;
  }

  panel.classList.remove("hidden");
  list.innerHTML = "";

  items.forEach((text) => {
    const item = document.createElement("div");
    item.className = "insight-item";
    item.innerHTML = `
      <span class="item-icon">${defaultIcon}</span>
      <span>${escapeHtml(text)}</span>
    `;
    list.appendChild(item);
  });
}

// ─── Skill Gap Analysis ─────────────────────────────────────
function renderSkillGaps(gaps) {
  const panel = document.getElementById("skill-gap-panel");
  const list = document.getElementById("skill-gap-list");

  if (!gaps || gaps.length === 0) {
    panel.classList.add("hidden");
    return;
  }

  panel.classList.remove("hidden");
  list.innerHTML = "";

  gaps.forEach((gap) => {
    const item = document.createElement("div");
    item.className = "gap-item";

    const importanceCls = `importance-${gap.importance.replace(/\s+/g, "-")}`;

    item.innerHTML = `
      <div class="gap-header">
        <span class="gap-skill">${escapeHtml(gap.skill)}</span>
        <span class="importance-badge ${importanceCls}">${escapeHtml(gap.importance)}</span>
      </div>
      <p class="gap-hint">${escapeHtml(gap.learning_hint)}</p>
    `;
    list.appendChild(item);
  });
}

// ─── ATS Status ──────────────────────────────────────────────
function updateATSStatus(report) {
  const atsStatus = document.getElementById("ats-status");
  if (!atsStatus) return;

  const hasShortWarning = report.warnings.some((w) =>
    w.toLowerCase().includes("short")
  );
  const skillsCount =
    report.candidate.skills.length + report.candidate.tools.length;

  atsStatus.className = "ats-status";
  if (hasShortWarning) {
    atsStatus.textContent = "Risk";
    atsStatus.classList.add("risk");
  } else if (skillsCount < 4) {
    atsStatus.textContent = "Warning";
    atsStatus.classList.add("warning");
  } else {
    atsStatus.textContent = "Excellent";
    atsStatus.classList.add("excellent");
  }
}

// ─── Confetti ────────────────────────────────────────────────
function fireConfetti() {
  const canvas = document.getElementById("confetti-canvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  canvas.style.display = "block";

  let particles = [];
  const colors = ["#D97706", "#059669", "#2563EB", "#14B8A6", "#F43F5E", "#8B5CF6"];

  for (let i = 0; i < 100; i++) {
    particles.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height - canvas.height,
      r: Math.random() * 5 + 3,
      d: Math.random() * canvas.height,
      color: colors[Math.floor(Math.random() * colors.length)],
      tilt: Math.random() * 10 - 5,
      tiltAngleIncremental: Math.random() * 0.07 + 0.02,
      tiltAngle: 0,
    });
  }

  const startTime = Date.now();

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let active = false;

    particles.forEach((p) => {
      p.tiltAngle += p.tiltAngleIncremental;
      p.y += (Math.cos(p.d) + 3 + p.r / 2) / 2;
      p.x += Math.sin(p.tiltAngle);
      p.tilt = Math.sin(p.tiltAngle - p.r / 2) * 5;

      if (p.y < canvas.height) active = true;

      ctx.beginPath();
      ctx.lineWidth = p.r;
      ctx.strokeStyle = p.color;
      ctx.moveTo(p.x + p.tilt + p.r / 2, p.y);
      ctx.lineTo(p.x + p.tilt, p.y + p.tilt + p.r / 2);
      ctx.stroke();
    });

    if (active && Date.now() - startTime < 3500) {
      requestAnimationFrame(draw);
    } else {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      canvas.style.display = "none";
    }
  }

  draw();
}

// ─── Interactive Chip Linker ─────────────────────────────────
function setupInteractiveChips() {
  const chips = matchingSkills.querySelectorAll(".chip");
  chips.forEach((chip) => {
    const text = chip.textContent.trim().toLowerCase();
    if (text === "none found") return;

    chip.addEventListener("click", () => {
      const evidenceItems = evidenceList.querySelectorAll(".evidence-item");
      let foundItem = null;
      evidenceItems.forEach((item) => {
        const strongEl = item.querySelector("strong");
        if (strongEl && strongEl.textContent.toLowerCase().includes(text)) {
          foundItem = item;
        }
      });

      if (foundItem) {
        evidenceItems.forEach((i) => i.classList.remove("highlighted"));
        chips.forEach((c) => c.classList.remove("highlighted"));

        foundItem.classList.add("highlighted");
        chip.classList.add("highlighted");
        foundItem.scrollIntoView({ behavior: "smooth", block: "center" });

        setTimeout(() => {
          foundItem.classList.remove("highlighted");
          chip.classList.remove("highlighted");
        }, 2500);
      }
    });
  });
}

// ─── What-If Simulator ──────────────────────────────────────
function setupSimulator(report) {
  if (!report.missing_skills || report.missing_skills.length === 0) {
    simulatorPanel.classList.add("hidden");
    return;
  }

  simulatorPanel.classList.remove("hidden");
  simulatorChips.innerHTML = "";

  report.missing_skills.forEach((skill) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = `+ ${skill}`;
    chip.addEventListener("click", () => {
      if (simulatedAddedSkills.includes(skill)) {
        simulatedAddedSkills = simulatedAddedSkills.filter((s) => s !== skill);
        chip.classList.remove("simulated");
      } else {
        simulatedAddedSkills.push(skill);
        chip.classList.add("simulated");
      }
      updateSimulationUI();
    });
    simulatorChips.appendChild(chip);
  });
}

function updateSimulationUI() {
  if (!originalReport) return;

  const requiredCount =
    originalReport.matching_skills.length +
    originalReport.missing_skills.length;
  const currentMatchedCount =
    originalReport.matching_skills.length + simulatedAddedSkills.length;

  let skillPoints = requiredCount > 0
    ? Math.round(70 * (currentMatchedCount / requiredCount))
    : 25;

  const breakdown = originalReport.score_breakdown.components;
  let otherPoints = 0;
  breakdown.forEach((comp) => {
    if (comp.name.toLowerCase() !== "skill coverage") {
      otherPoints += comp.points;
    }
  });

  const newScore = Math.min(100, skillPoints + otherPoints);
  const gain = newScore - originalReport.fit_score;

  const simScoreVal = document.getElementById("simulated-score-val");
  const simGain = document.getElementById("simulated-gain");
  const feedback = document.getElementById("simulator-feedback");

  simScoreVal.textContent = newScore;
  if (gain > 0) {
    simGain.textContent = `(+${gain} gain)`;
    simGain.className = "sim-gain";
  } else {
    simGain.textContent = "(no change)";
    simGain.className = "sim-gain muted";
  }

  feedback.classList.remove("hidden");

  // Update ring
  const ringFill = document.getElementById("score-ring-fill");
  const circumference = 327;
  const offset = circumference - (circumference * newScore) / 100;
  if (ringFill) ringFill.style.strokeDashoffset = offset;
  fitScore.textContent = newScore;
}

resetSimulationBtn.addEventListener("click", () => {
  simulatedAddedSkills = [];
  simulatorChips
    .querySelectorAll(".chip")
    .forEach((c) => c.classList.remove("simulated"));
  document.getElementById("simulator-feedback").classList.add("hidden");
  if (originalReport) updateScoreUI(originalReport.fit_score);
});

// ─── Render Helpers ──────────────────────────────────────────
function renderChips(target, values, muted) {
  target.innerHTML = "";
  if (!values.length) {
    const chip = document.createElement("span");
    chip.className = `chip ${muted ? "muted-chip" : ""}`.trim();
    chip.textContent = "None found";
    target.appendChild(chip);
    return;
  }

  values.forEach((value) => {
    const chip = document.createElement("span");
    chip.className = `chip ${muted ? "muted-chip" : ""}`.trim();
    chip.textContent = value;
    target.appendChild(chip);
  });
}

function renderEvidence(items) {
  evidenceList.innerHTML = "";
  if (!items.length) {
    evidenceList.innerHTML =
      '<div class="evidence-item"><p>No strong evidence snippets were found.</p></div>';
    return;
  }

  items.forEach((item) => {
    const card = document.createElement("div");
    card.className = "evidence-item";
    card.innerHTML = `
      <strong>${escapeHtml(item.term)} <span class="confidence">(${escapeHtml(item.category)})</span></strong>
      <p>${escapeHtml(item.snippet)}</p>
    `;
    evidenceList.appendChild(card);
  });
}

function renderNotes(report) {
  const notes = [
    `Candidate skills: ${report.candidate.skills.join(", ") || "None extracted"}`,
    `Candidate tools: ${report.candidate.tools.join(", ") || "None extracted"}`,
    `Candidate education: ${report.candidate.education.join(", ") || "None extracted"}`,
    `Job title: ${report.job.title || "Not detected"}`,
    `Job seniority: ${report.job.seniority || "Not detected"}`,
  ];

  if (report.warnings.length) {
    notes.push(...report.warnings);
  }

  profileNotes.innerHTML = "";
  notes.forEach((note) => {
    const item = document.createElement("div");
    item.className = "note-item";
    item.innerHTML = `<p>${escapeHtml(note)}</p>`;
    profileNotes.appendChild(item);
  });
}

// ─── Loading & Error ─────────────────────────────────────────
function setLoading(isLoading) {
  analyzeButton.disabled = isLoading;
  analyzeButton.innerHTML = isLoading
    ? '<span class="btn-icon">⏳</span> Analyzing...'
    : '<span class="btn-icon">⚡</span> Analyze Candidate';

  if (isLoading) {
    emptyState.classList.add("hidden");
    results.classList.add("hidden");
    loadingSkeleton.classList.remove("hidden");
  } else {
    loadingSkeleton.classList.add("hidden");
  }
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function capitalize(value) {
  if (!value) return "Low";
  return value.charAt(0).toUpperCase() + value.slice(1);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}
