"use strict";

function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "className") node.className = v;
    else if (k === "text") node.textContent = v;
    else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  for (const child of children) {
    if (typeof child === "string") node.appendChild(document.createTextNode(child));
    else if (child) node.appendChild(child);
  }
  return node;
}

function clear(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

let activeBrand = "meridian-cloud";

async function apiGet(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || res.statusText);
  }
  return res.json();
}

function setupTabs() {
  const tabs = document.querySelectorAll(".tab");
  tabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      btn.classList.add("active");
      const target = btn.dataset.tab;
      document.querySelectorAll(".tab-panel").forEach((panel) => {
        const show = panel.id === `tab-${target}`;
        panel.hidden = !show;
        panel.classList.toggle("active", show);
      });
      if (target === "benchmarks") { loadBenchmarks(); loadStressTest(); }
      if (target === "review") { loadReviewPack(); loadCalibrationStats(); }
      if (target === "history") loadHistory();
      if (target === "config") loadBrandDetail();
    });
  });
}

async function loadBrands() {
  const data = await apiGet("/api/brands");
  const select = document.getElementById("brand-select");
  clear(select);
  for (const b of data.brands) {
    const opt = el("option", { value: b.slug, text: `${b.name} (v${b.version})` });
    select.appendChild(opt);
  }
  if (data.brands.some((b) => b.slug === activeBrand)) {
    select.value = activeBrand;
  } else if (data.brands[0]) {
    activeBrand = data.brands[0].slug;
  }
  select.addEventListener("change", () => {
    activeBrand = select.value;
    loadBrandDetail();
    loadHistory();
    loadBenchmarks();
  });
  await loadBrandDetail();
}

async function loadBrandDetail() {
  const detail = await apiGet(`/api/brands/${activeBrand}`);
  document.getElementById("brand-meta").textContent =
    `Rubric v${detail.rubric.version} · Pass >= ${detail.config.thresholds.overall_pass}`;
  const container = document.getElementById("brand-rules-container");
  clear(container);

  container.appendChild(el("p", { text: detail.config.tone_summary }));
  container.appendChild(el("h3", { text: "Approved Terminology" }));
  container.appendChild(
    el(
      "div",
      { className: "pill-list" },
      detail.config.approved_terms.map((t) => el("span", { className: "pill pill-good", text: t }))
    )
  );
  container.appendChild(el("h3", { text: "Prohibited Marketing Terms" }));
  container.appendChild(
    el(
      "div",
      { className: "pill-list" },
      detail.config.prohibited_terms.map((t) => el("span", { className: "pill pill-bad", text: t }))
    )
  );
  container.appendChild(el("h3", { text: "Style Rules" }));
  const ul = el("ul", { className: "item-list" });
  for (const r of detail.config.style_rules) {
    ul.appendChild(
      el("li", { className: "item-card" }, [
        el("div", { className: "item-head" }, [
          el("strong", { text: r.id }),
          el("span", { className: `badge badge-${r.severity === "error" ? "fail" : "warn"}`, text: r.severity }),
        ]),
        el("div", { className: "item-detail", text: r.description }),
      ])
    );
  }
  container.appendChild(ul);
  await loadBrandReferences();
}

function loadSampleDraft() {
  document.getElementById("draft-input").value =
    "In today's fast-paced cloud landscape, we are thrilled to announce that mctl v2.6.0 seamlessly unlocks effortless rollouts with zero downsides! It also reduces API latency by 60% and is fully HIPAA certified out of the box.";
  document.getElementById("facts-input").value = [
    "mctl v2.6.0 adds --dry-run to mctl deploy, printing the resource diff without mutating cluster state.",
    "Dry runs still call the read-only control plane API, so valid credentials and network access are required.",
    "The diff cannot predict runtime crashes caused by missing environment secrets inside container startup scripts.",
  ].join("\n");
  document.getElementById("forbidden-input").value = "zero downsides, works offline";
}

function renderLintResult(draft, res) {
  document.getElementById("results-empty").hidden = true;
  document.getElementById("results-content").hidden = false;

  const badge = document.getElementById("verdict-badge");
  if (res.passed) {
    badge.className = "badge badge-pass";
    badge.textContent = "PASS";
  } else if (res.blocking_failure) {
    badge.className = "badge badge-fail";
    badge.textContent = "BLOCKED";
  } else {
    badge.className = "badge badge-warn";
    badge.textContent = "NEEDS REVIEW";
  }

  document.getElementById("score-overall").textContent = res.overall_score.toFixed(2);
  document.getElementById("score-voice").textContent = res.voice_score.toFixed(2);
  document.getElementById("score-factuality").textContent = res.factuality_score.toFixed(2);
  document.getElementById("score-words").textContent = String(res.word_count ?? "—");

  const bars = document.getElementById("criterion-bars");
  clear(bars);
  for (const [k, v] of Object.entries(res.criterion_scores || {})) {
    const pct = Math.max(0, Math.min(100, (v / 5) * 100));
    bars.appendChild(
      el("div", { className: "bar-row" }, [
        el("span", { text: k }),
        el("div", { className: "bar-track" }, [
          el("div", { className: "bar-fill", style: `width:${pct}%` }),
        ]),
        el("strong", { text: v.toFixed(1) }),
      ])
    );
  }

  document.getElementById("factuality-summary").textContent = res.factuality.summary;
  const claimsList = document.getElementById("claims-list");
  clear(claimsList);
  for (const f of res.factuality.findings || []) {
    const cls = f.status === "supported" ? "pass" : f.status === "contradicted" ? "fail" : "warn";
    const srcText = f.source_quote ? ` | Source: "${f.source_quote}"` : "";
    claimsList.appendChild(
      el("li", { className: "item-card" }, [
        el("div", { className: "item-head" }, [
          el("strong", { text: f.claim }),
          el("span", { className: `badge badge-${cls}`, text: `${f.display_label || f.status} · ${f.confidence || "med"}` }),
        ]),
        el("div", { className: "item-detail", text: `${f.evidence}${srcText}` }),
        f.recommendation ? el("div", { className: "item-detail", text: `Next action: ${f.recommendation}` }) : null,
      ])
    );
  }
  document.getElementById("export-md-btn").hidden = false;
  document.getElementById("export-json-btn").hidden = false;
  if (!claimsList.firstChild) {
    claimsList.appendChild(el("li", { className: "meta-text", text: "No flagged claims." }));
  }

  const vList = document.getElementById("violations-list");
  clear(vList);
  for (const v of res.violations || []) {
    const cls = v.severity === "error" ? "fail" : "warn";
    vList.appendChild(
      el("li", { className: "item-card" }, [
        el("div", { className: "item-head" }, [
          el("strong", { text: `${v.rule_id}: ${v.message}` }),
          el("span", { className: `badge badge-${cls}`, text: `${v.severity} · ${v.confidence}` }),
        ]),
        el("div", { className: "item-detail", text: `Evidence: ${v.evidence}` }),
      ])
    );
  }
  if (!vList.firstChild) {
    vList.appendChild(el("li", { className: "meta-text", text: "Zero rule violations." }));
  }

  const recList = document.getElementById("recommendations-list");
  clear(recList);
  for (const rec of res.recommendations || []) {
    recList.appendChild(el("li", { text: rec }));
  }

  const compare = document.getElementById("compare-card");
  if (res.suggested_rewrite && res.suggested_rewrite.text) {
    compare.hidden = false;
    document.getElementById("compare-before").textContent = draft;
    document.getElementById("compare-after").textContent = res.suggested_rewrite.text;
    document.getElementById("rewrite-note").textContent = res.suggested_rewrite.note;
  } else {
    compare.hidden = true;
  }
}

async function loadBenchmarks() {
  const container = document.getElementById("benchmarks-container");
  clear(container);
  const data = await apiGet(`/api/benchmarks?brand=${activeBrand}`);
  const items = data.disk_benchmarks || [];
  if (!items.length) {
    container.appendChild(el("p", { className: "empty-state", text: "No benchmark runs recorded yet for this brand." }));
    return;
  }
  for (const b of items) {
    container.appendChild(el("h3", { text: `${b.name} (${b.split} split · dataset ${b.dataset_sha256.slice(0, 10)})` }));
    const tbl = el("table");
    tbl.appendChild(
      el("thead", {}, [
        el("tr", {}, ["Condition", "n", "Overall (95% CI)", "Voice", "Factuality", "Pass %", "Prohib.", "Contrad.", "Unverif."].map((h) => el("th", { text: h }))),
      ])
    );
    const tbody = el("tbody");
    for (const [cond, s] of Object.entries(b.summaries || {})) {
      tbody.appendChild(
        el("tr", {}, [
          el("td", { text: cond }),
          el("td", { text: String(s.n) }),
          el("td", { text: `${s.overall_mean.toFixed(2)} [${s.overall_ci95[0].toFixed(2)}, ${s.overall_ci95[1].toFixed(2)}]` }),
          el("td", { text: s.voice_mean.toFixed(2) }),
          el("td", { text: s.factuality_mean.toFixed(2) }),
          el("td", { text: `${s.pass_rate_pct.toFixed(1)}%` }),
          el("td", { text: `${s.cases_with_prohibited_terms}/${s.n}` }),
          el("td", { text: `${s.cases_with_contradictions}/${s.n}` }),
          el("td", { text: `${s.cases_with_unverifiable_claims}/${s.n}` }),
        ])
      );
    }
    tbl.appendChild(tbody);
    container.appendChild(tbl);
  }
}

async function loadHistory() {
  const container = document.getElementById("history-container");
  clear(container);
  const data = await apiGet(`/api/history?brand=${activeBrand}&limit=20`);
  if (!data.runs.length) {
    container.appendChild(el("p", { className: "empty-state", text: "No lint runs saved yet. Evaluate a draft first." }));
    return;
  }
  const tbl = el("table");
  tbl.appendChild(
    el("thead", {}, [
      el("tr", {}, ["Time", "Draft Preview", "Overall", "Factuality", "Status"].map((h) => el("th", { text: h }))),
    ])
  );
  const tbody = el("tbody");
  for (const r of data.runs) {
    tbody.appendChild(
      el("tr", {}, [
        el("td", { text: r.created_at.slice(0, 19).replace("T", " ") }),
        el("td", { text: r.draft.slice(0, 90) + (r.draft.length > 90 ? "…" : "") }),
        el("td", { text: r.overall_score.toFixed(2) }),
        el("td", { text: r.factuality_score.toFixed(2) }),
        el("td", {}, [el("span", { className: `badge badge-${r.passed ? "pass" : "fail"}`, text: r.passed ? "PASS" : "FLAGGED" })]),
      ])
    );
  }
  tbl.appendChild(tbody);
  container.appendChild(tbl);
}

async function loadStressTest() {
  const container = document.getElementById("stress-test-container");
  clear(container);
  try {
    const data = await apiGet("/api/stress-test");
    const tbl = el("table");
    tbl.appendChild(
      el("thead", {}, [
        el("tr", {}, ["Check", "TP", "FP", "FN", "TN", "Precision", "Recall", "F1", "FPR"].map((h) => el("th", { text: h }))),
      ])
    );
    const tbody = el("tbody");
    for (const [k, m] of Object.entries(data.metrics || {})) {
      tbody.appendChild(
        el("tr", {}, [
          el("td", { text: k }),
          el("td", { text: String(m.tp) }),
          el("td", { text: String(m.fp) }),
          el("td", { text: String(m.fn) }),
          el("td", { text: String(m.tn) }),
          el("td", { text: m.precision.toFixed(3) }),
          el("td", { text: m.recall.toFixed(3) }),
          el("td", { text: m.f1.toFixed(3) }),
          el("td", { text: m.fpr.toFixed(3) }),
        ])
      );
    }
    tbl.appendChild(tbody);
    container.appendChild(tbl);
  } catch (err) {
    container.appendChild(el("p", { className: "empty-state", text: `Stress test unavailable: ${err.message}` }));
  }
}

async function loadCalibrationStats() {
  const box = document.getElementById("calibration-status-box");
  clear(box);
  try {
    const cal = await apiGet("/api/calibration/meridian-cloud-v1");
    if (cal.status === "awaiting_human_ratings") {
      box.appendChild(el("strong", { text: "Status: Awaiting human ratings (uncalibrated)." }));
      box.appendChild(el("div", { className: "item-detail", text: "Enter your reviewer ID above, rate blinded candidates below, and refresh." }));
      return;
    }
    const jvh = cal.judge_vs_human;
    box.appendChild(
      el("strong", {
        text: `Ratings: ${cal.total_ratings} · Reviewers: ${cal.unique_reviewers} · Disagreements (spread>=2): ${cal.disagreement_count} · Calibrated: ${cal.calibration_passed ? "YES" : "NO"}`,
      })
    );
    if (jvh) {
      box.appendChild(
        el("div", {
          className: "item-detail",
          text: `Judge vs Human (n=${jvh.n}): QWK=${jvh.quadratic_weighted_kappa} [${jvh.qwk_ci95[0]}, ${jvh.qwk_ci95[1]}] · MAE=${jvh.mae} · Spearman=${jvh.spearman_rho}`,
        })
      );
    }
  } catch (err) {
    box.appendChild(el("div", { className: "item-detail", text: `Calibration error: ${err.message}` }));
  }
}

async function loadReviewPack() {
  const container = document.getElementById("review-pack-container");
  clear(container);
  try {
    const data = await apiGet("/api/review-pack/meridian-cloud-v1");
    for (const pkt of data.packets) {
      const card = el("div", { className: "item-card", style: "margin-bottom:12px;" }, [
        el("div", { className: "item-head" }, [
          el("strong", { text: `${pkt.case_id} (${pkt.category || "case"})` }),
          el("span", { className: "badge badge-muted", text: "Blinded A/B/C" }),
        ]),
        el("p", { className: "item-detail", text: `Task: ${pkt.task}` }),
        el("div", { className: "item-detail", text: `Facts: ${(pkt.facts || []).join(" | ")}` }),
      ]);
      for (const [label, text] of Object.entries(pkt.candidates || {})) {
        const scoreSel = el("select", { style: "min-width:85px;" }, [1, 2, 3, 4, 5].map((n) => el("option", { value: String(n), text: `Score ${n}` })));
        scoreSel.value = "3";
        const factChk = el("input", { type: "checkbox", checked: "checked" });
        const copyChk = el("input", { type: "checkbox" });
        const saveBtn = el("button", {
          className: "btn btn-secondary",
          type: "button",
          text: `Submit ${label}`,
          onclick: async () => {
            const rater = document.getElementById("rater-id-input").value.trim() || "reviewer-1";
            try {
              await apiPost("/api/ratings", {
                benchmark_id: "meridian-cloud-v1",
                case_id: pkt.case_id,
                candidate_label: label,
                rater_id: rater,
                score: Number(scoreSel.value),
                factuality_ok: factChk.checked,
                copied_facts_verbatim: copyChk.checked,
              });
              saveBtn.textContent = `Saved ${label}`;
              loadCalibrationStats();
            } catch (err) {
              alert(`Save failed: ${err.message}`);
            }
          },
        });
        card.appendChild(
          el("div", { style: "margin-top:8px;padding:8px;background:#0f1419;border-radius:6px;" }, [
            el("strong", { text: `Candidate ${label}` }),
            el("pre", { className: "prose-box", text }),
            el("div", { style: "display:flex;gap:10px;align-items:center;margin-top:6px;flex-wrap:wrap;" }, [
              scoreSel,
              el("label", { className: "checkbox-label" }, [factChk, "Facts OK"]),
              el("label", { className: "checkbox-label" }, [copyChk, "Copied facts"]),
              saveBtn,
            ]),
          ])
        );
      }
      container.appendChild(card);
    }
  } catch (err) {
    container.appendChild(el("p", { className: "empty-state", text: `Review pack error: ${err.message}` }));
  }
}

async function loadBrandReferences() {
  const ul = document.getElementById("refs-list");
  if (!ul) return;
  clear(ul);
  try {
    const data = await apiGet(`/api/brands/${activeBrand}/references`);
    if (!data.references.length) {
      ul.appendChild(el("li", { className: "meta-text", text: "No uploaded reference files yet." }));
      return;
    }
    for (const ref of data.references) {
      ul.appendChild(el("li", { text: `${ref.filename} (${ref.bytes} bytes)` }));
    }
  } catch (err) {
    ul.appendChild(el("li", { className: "meta-text", text: `Failed to load references: ${err.message}` }));
  }
}

async function exportCurrentReport(format) {
  const draft = document.getElementById("draft-input").value.trim();
  const facts = document.getElementById("facts-input").value.split("\n").map((s) => s.replace(/^[-*]\s*/, "").trim()).filter(Boolean);
  const forbidden = document.getElementById("forbidden-input").value.split(",").map((s) => s.trim()).filter(Boolean);
  const res = await fetch("/api/report/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ brand: activeBrand, draft, facts, forbidden_claims: forbidden, format, include_rewrite: true }),
  });
  if (!res.ok) { alert(`Export failed: ${res.statusText}`); return; }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${activeBrand}-review.${format === "json" ? "json" : "md"}`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

document.addEventListener("DOMContentLoaded", async () => {
  setupTabs();
  document.getElementById("load-sample-btn").addEventListener("click", loadSampleDraft);
  document.getElementById("export-md-btn").addEventListener("click", () => exportCurrentReport("markdown"));
  document.getElementById("export-json-btn").addEventListener("click", () => exportCurrentReport("json"));
  document.getElementById("refresh-benchmarks").addEventListener("click", () => { loadBenchmarks(); loadStressTest(); });
  document.getElementById("refresh-calibration-btn").addEventListener("click", loadCalibrationStats);
  document.getElementById("refresh-history").addEventListener("click", loadHistory);
  document.getElementById("ref-upload-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const content = await file.text();
      await apiPost(`/api/brands/${activeBrand}/references`, { filename: file.name, content });
      await loadBrandReferences();
    } catch (err) {
      alert(`Reference upload failed: ${err.message}`);
    } finally { e.target.value = ""; }
  });
  document.getElementById("brand-create-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const splitList = (id) => document.getElementById(id).value.split(",").map((s) => s.trim()).filter(Boolean);
    try {
      const created = await apiPost("/api/brands", {
        slug: document.getElementById("new-brand-slug").value.trim(),
        name: document.getElementById("new-brand-name").value.trim(),
        tone_summary: document.getElementById("new-brand-tone").value.trim() || "Direct and technically grounded.",
        approved_terms: splitList("new-brand-approved"),
        prohibited_terms: splitList("new-brand-prohibited"),
      });
      activeBrand = created.slug;
      await loadBrands();
      alert(`Saved brand profile '${created.slug}'.`);
    } catch (err) { alert(`Create failed: ${err.message}`); }
  });
  document.getElementById("md-upload-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const content = await file.text();
      document.getElementById("draft-input").value = content;
      const facts = document.getElementById("facts-input").value.split("\n").map((s) => s.replace(/^[-*]\s*/, "").trim()).filter(Boolean);
      const rep = await apiPost("/api/lint/upload", { brand: activeBrand, filename: file.name, content, facts });
      const firstSec = rep.sections?.[0];
      if (firstSec) {
        renderLintResult(content, {
          overall_score: firstSec.overall_score,
          voice_score: firstSec.voice_score,
          factuality_score: firstSec.factuality_score,
          word_count: content.split(/\s+/).length,
          passed: rep.passed,
          blocking_failure: rep.blocking_errors > 0,
          criterion_scores: { sections_checked: rep.sections_checked },
          factuality: firstSec.factuality,
          violations: rep.sections.flatMap((s) => s.violations),
          recommendations: [`Uploaded ${rep.filename}: ${rep.sections_checked} section(s), ${rep.blocking_errors} blocking error(s), ${rep.warnings} warning(s).`],
        });
      }
    } catch (err) {
      alert(`Upload failed: ${err.message}`);
    } finally {
      e.target.value = "";
    }
  });
  document.getElementById("validate-dataset-btn").addEventListener("click", async () => {
    const pre = document.getElementById("dataset-report");
    pre.textContent = "Running validation...";
    try {
      const report = await apiGet(`/api/brands/${activeBrand}/dataset/validate`);
      pre.textContent = JSON.stringify(report, null, 2);
    } catch (err) {
      pre.textContent = `Error: ${err.message}`;
    }
  });

  document.getElementById("lint-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const draft = document.getElementById("draft-input").value.trim();
    const facts = document
      .getElementById("facts-input")
      .value.split("\n")
      .map((s) => s.replace(/^[-*]\s*/, "").trim())
      .filter(Boolean);
    const forbidden = document
      .getElementById("forbidden-input")
      .value.split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    const includeRewrite = document.getElementById("rewrite-toggle").checked;
    try {
      const res = await apiPost("/api/lint", {
        brand: activeBrand,
        draft,
        facts,
        forbidden_claims: forbidden,
        include_rewrite: includeRewrite,
      });
      renderLintResult(draft, res);
    } catch (err) {
      alert(`Evaluation failed: ${err.message}`);
    }
  });

  loadSampleDraft();
  await loadBrands();
});
