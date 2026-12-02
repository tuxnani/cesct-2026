/* CESCT Classical Telugu Resource Derivation Workbench — Interactive Frontend */

let CURRENT_SESSION_ID = null;
let CURRENT_DATA = null;
let SAMPLES_CACHE = {};

const METER_COLORS = {
  "Utpalamāla": "#1d3557",
  "Campakamāla": "#2a6f97",
  "Śārdūlavikrīḍita": "#9b2226",
  "Mattēbhavikrīḍita": "#ae2012",
  "Kanda": "#b07d2b",
  "Āṭaveladi": "#2d6a4f",
  "Tēṭagīti": "#40916c",
  "Sīsamu": "#6a4c93",
  "Dvipada": "#bc6c25",
  "Vacanamu (Prose)": "#64748b",
};

function esc(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// ---------------------------------------------------------------------------
// Initialization & Sample Loading
// ---------------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.add("active");
    });
  });

  fetch("/api/samples")
    .then((r) => r.json())
    .then((res) => {
      (res.samples || []).forEach((s) => {
        SAMPLES_CACHE[s.id] = s.text;
      });
      if (SAMPLES_CACHE["classical_anthology"] && !document.getElementById("primaryText").value.trim()) {
        document.getElementById("primaryText").value = SAMPLES_CACHE["classical_anthology"];
      }
    })
    .catch(() => {});
});

function loadSample(id, isComparison = false) {
  const txt = SAMPLES_CACHE[id];
  if (!txt) return;
  if (isComparison) {
    document.getElementById("compText").value = txt;
    document.getElementById("compTitle").value = "Sumatī–Vemana Śatakam";
  } else {
    document.getElementById("primaryText").value = txt;
    document.getElementById("docTitle").value = "Classical Telugu Anthology (3 Cantos)";
  }
}

function toggleComparisonPanel() {
  const p = document.getElementById("comparisonPanel");
  p.style.display = p.style.display === "none" ? "block" : "none";
}

function readFileIntoTextarea(input, textareaId, titleId) {
  const file = input.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (e) => {
    document.getElementById(textareaId).value = e.target.result;
    document.getElementById(titleId).value = file.name.replace(/\.txt$/i, "");
  };
  reader.readAsText(file, "UTF-8");
}

function downloadExport(fmt) {
  if (!CURRENT_SESSION_ID) return;
  window.location.href = `/api/export/${CURRENT_SESSION_ID}/${fmt}`;
}

// ---------------------------------------------------------------------------
// Main Analysis Trigger
// ---------------------------------------------------------------------------

async function runDerivation() {
  const text = document.getElementById("primaryText").value.trim();
  if (!text) {
    alert("Please paste or upload Classical Telugu plain text first.");
    return;
  }
  const title = document.getElementById("docTitle").value.trim() || "Classical Telugu Text";
  const compVisible = document.getElementById("comparisonPanel").style.display !== "none";
  const compText = compVisible ? document.getElementById("compText").value.trim() : "";
  const compTitle = document.getElementById("compTitle").value.trim() || "Comparison Text";
  const kwicWindow = parseInt(document.getElementById("kwicWindow").value, 10) || 4;

  const btn = document.getElementById("runBtn");
  const status = document.getElementById("statusText");
  btn.disabled = true;
  status.textContent = "Deriving all 10 linguistic & prosodic resource modules...";

  try {
    const resp = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        title,
        comparison_text: compText || null,
        comparison_title: compTitle,
        kwic_window: kwicWindow,
      }),
    });
    if (!resp.ok) {
      const err = await resp.json();
      throw new Error(err.detail || "Analysis failed");
    }
    const payload = await resp.json();
    CURRENT_SESSION_ID = payload.session_id;
    CURRENT_DATA = payload.data;

    document.getElementById("exportBar").style.display = "flex";
    document.getElementById("resultsArea").style.display = "block";
    renderAllModules(CURRENT_DATA);
    status.textContent = `Derived successfully (${CURRENT_DATA.statistics.overview.tokens} tokens, ${CURRENT_DATA.statistics.overview.verses} verses).`;
  } catch (err) {
    status.textContent = `Error: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
}

function renderAllModules(d) {
  renderTopKpis(d);
  renderTab1Preprocessing(d.preprocessing);
  renderTab2Statistics(d.statistics);
  renderTab3Lexical(d.lexical);
  renderTab4Collocations(d.collocations);
  renderTab5Morphology(d.morphology);
  renderTab6Etymology(d.etymology);
  renderTab7Prosody(d.prosody);
  renderTab8Stylometry(d.stylometry);
  renderTab9Semantics(d.semantics);
  renderTab10Reference(d.reference, d.prosody);
}

// ---------------------------------------------------------------------------
// Top KPIs
// ---------------------------------------------------------------------------

function renderTopKpis(d) {
  const s = d.statistics.overview;
  const e = d.etymology.summary;
  const p = d.prosody.summary;
  document.getElementById("topKpiStrip").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Structure</div><div class="kpi-val">${s.cantos} / ${s.verses}</div><div class="kpi-sub">Cantos · Verses (${s.lines} lines)</div></div>
    <div class="kpi-card"><div class="kpi-label">Tokens / Types</div><div class="kpi-val">${s.tokens} / ${s.types}</div><div class="kpi-sub">TTR ${s.ttr} · STTR ${s.sttr}</div></div>
    <div class="kpi-card gold"><div class="kpi-label">Hapax / Dis</div><div class="kpi-val">${s.hapax_count} / ${s.dis_legomena_count}</div><div class="kpi-sub">${(s.hapax_ratio * 100).toFixed(1)}% hapax types</div></div>
    <div class="kpi-card accent"><div class="kpi-label">Tatsama / Dēśya</div><div class="kpi-val">${e.tatsama_pct}% / ${e.desya_pct}%</div><div class="kpi-sub">Skt:Native = ${e.sanskrit_to_native_ratio}</div></div>
    <div class="kpi-card"><div class="kpi-label">Dominant Meter</div><div class="kpi-val" style="font-size:1.05rem;">${esc(p.dominant_meter)}</div><div class="kpi-sub">${p.unique_meters} meters detected</div></div>
    <div class="kpi-card gold"><div class="kpi-label">Yati / Prāsa</div><div class="kpi-val">${p.yati_compliance_pct}% / ${p.prasa_compliance_pct}%</div><div class="kpi-sub">${p.yati_violations} yati · ${p.prasa_violations} prāsa flags</div></div>
  `;
}

// ---------------------------------------------------------------------------
// Helper: Reusable Table & Bar Builders
// ---------------------------------------------------------------------------

function makeTable(headers, rows) {
  if (!rows || !rows.length) return `<p class="muted">No items detected.</p>`;
  const ths = headers.map((h) => `<th>${esc(h)}</th>`).join("");
  const trs = rows
    .map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`)
    .join("");
  return `<div class="table-wrap"><table><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`;
}

function makeBars(items, maxVal) {
  if (!items || !items.length) return `<p class="muted">No data.</p>`;
  const m = maxVal || Math.max(...items.map((x) => x.value), 1);
  return items
    .map(
      (it) => `
      <div class="bar-row">
        <div class="bar-label" title="${esc(it.label)}">${esc(it.label)}</div>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.max(2, (it.value / m) * 100).toFixed(1)}%"></div></div>
        <div class="bar-num">${esc(it.display ?? it.value)}</div>
      </div>`
    )
    .join("");
}

// ---------------------------------------------------------------------------
// Tab 1: Preprocessing Outputs
// ---------------------------------------------------------------------------

function renderTab1Preprocessing(p) {
  const log = p.ocr_cleanup_log;
  const sv = p.sandhi_viccheda || {};
  const el = document.getElementById("tab-1");
  el.innerHTML = `
    <div class="card">
      <h3>Pre-Concordance Sandhi Vicchēda (Padacchēda) Engine — Live Sandbox &amp; Corpus Summary</h3>
      <p class="muted" style="margin-bottom:10px;">
        Surface tokens: <b>${sv.total_surface_tokens || 0}</b> → Padacchēda tokens: <b>${sv.total_padaccheda_tokens || 0}</b>
        (<b>${sv.tokens_split || 0}</b> tokens split · <b>${sv.split_rate_pct || 0}%</b> · expansion <b>${sv.expansion_ratio || 1}×</b>) — automatically applied <b>before</b> KWIC Concordance &amp; Index Verborum!
      </p>
      <div class="search-bar">
        <input type="text" id="sandhiSandboxInput" class="telugu" value="సంసేవితాంచత్పదాంభోజు నంభోజరాజీ సుహృత్తేజుఁ దేజోజయప్రాభవోద్దాము" placeholder="Paste any Classical Telugu compound or verse line to test Sandhi Vicchēda..." />
        <button class="btn btn-primary btn-sm" onclick="runSandhiSandbox()">Run Sandhi Vicchēda</button>
      </div>
      <div id="sandhiSandboxResult" style="margin-bottom:12px;"></div>
      <div class="grid-2">
        <div>
          <h4>Padacchēda (Sandhi-Resolved) Corpus Text</h4>
          <div class="pre-box telugu" style="max-height:260px;">${esc(sv.padaccheda_text || "")}</div>
        </div>
        <div>
          <h4>Detected Multi-Hop &amp; Cross-Word Sandhi Splits</h4>
          ${makeTable(
            ["Addr", "Surface Token", "Padacchēda Split", "Rules Applied", "Conf"],
            (sv.splits_table || []).slice(0, 80).map((s) => [
              `<code>${esc(s.address)}</code>`,
              `<b>${esc(s.surface)}</b>`,
              `<span style="color:var(--accent);font-weight:600;">${esc(s.split)}</span>`,
              esc(s.rule),
              s.confidence,
            ])
          )}
        </div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Normalized Classical Telugu Text (NFC + OCR Cleanup)</h3>
        <p class="muted" style="margin-bottom:8px;">
          ZWJ/ZWNJ fixed: <b>${log.zw_removed}</b> · Inline verse numbers stripped: <b>${log.inline_verse_nums_removed}</b> · Stray OCR punct removed: <b>${log.stray_punct_removed}</b>
        </p>
        <div class="pre-box telugu">${esc(p.normalized_text)}</div>
      </div>
      <div class="card">
        <h3>Multi-Script Transliteration Layers</h3>
        <div class="subtabs" id="translitTabs">
          <button class="subtab-btn active" onclick="showTranslitLayer('iso15919', this)">ISO 15919</button>
          <button class="subtab-btn" onclick="showTranslitLayer('iast', this)">IAST</button>
          <button class="subtab-btn" onclick="showTranslitLayer('roman', this)">Roman ASCII</button>
          <button class="subtab-btn" onclick="showTranslitLayer('itrans', this)">ITRANS</button>
          <button class="subtab-btn" onclick="showTranslitLayer('hk', this)">Harvard-Kyoto</button>
          <button class="subtab-btn" onclick="showTranslitLayer('devanagari', this)">Devanagari (देवनागरी)</button>
          <button class="subtab-btn" onclick="showTranslitLayer('kannada', this)">Kannada (ಕನ್ನಡ)</button>
        </div>
        <div class="pre-box" id="translitOutput">${esc(p.transliteration_layers.iso15919)}</div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Variant Spelling Table (Archaic vs. Modern Orthography)</h3>
        ${makeTable(
          ["Archaic Form", "Modern Equivalent", "ISO 15919", "Orthographic Features", "Count", "Addresses"],
          p.variant_spelling_table.map((v) => [
            `<b>${esc(v.archaic_form)}</b>`,
            esc(v.modern_form),
            esc(v.iso15919),
            esc(v.categories.join("; ")),
            v.count,
            esc(v.addresses.slice(0, 5).join(", ")),
          ])
        )}
      </div>
      <div class="card">
        <h3>Structural Token Index (canto.verse.line.word) — First ${p.structural_index.sample_tokens.length} of ${p.structural_index.total_indexed_tokens}</h3>
        ${makeTable(
          ["Address", "Token", "ISO 15919", "Devanagari", "Kannada", "Weights"],
          p.structural_index.sample_tokens.map((t) => [
            `<code>${esc(t.address)}</code>`,
            `<b>${esc(t.normalized)}</b>`,
            esc(t.iso15919),
            esc(t.devanagari),
            esc(t.kannada),
            `<code>${esc(t.weights)}</code>`,
          ])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Syllable (Akṣara) &amp; Laghu (I) / Guru (U) Weight Segmentation</h3>
      <p class="muted" style="margin-bottom:10px;">
        <span class="ak-pill ak-I" style="display:inline-flex;flex-direction:row;gap:4px;">Laghu (I · 1 mātrā)</span>
        <span class="ak-pill ak-U" style="display:inline-flex;flex-direction:row;gap:4px;">Guru (U · 2 mātrās)</span>
        Hover any akṣara to see its classical prosodic weight rule.
      </p>
      <div style="max-height:420px;overflow-y:auto;">
        ${p.syllable_segmentation
          .slice(0, 40)
          .map(
            (ln) => `
          <div style="margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #f0eadb;">
            <div style="font-size:0.8rem;color:var(--muted);"><code>${esc(ln.address)}</code> · ${ln.akshara_count} akṣaras · ${ln.matra_count} mātrās · <code>${esc(ln.weight_pattern)}</code></div>
            <div class="akshara-strip">
              ${ln.aksharas
                .map(
                  (a) => `<span class="ak-pill ak-${a.weight}" title="${esc(a.reason)}"><span>${esc(a.text)}</span><span class="ak-w">${a.weight}</span></span>`
                )
                .join("")}
            </div>
          </div>`
          )
          .join("")}
      </div>
    </div>
  `;
}

function showTranslitLayer(layer, btn) {
  document.querySelectorAll("#translitTabs .subtab-btn").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");
  document.getElementById("translitOutput").textContent = CURRENT_DATA.preprocessing.transliteration_layers[layer] || "";
}

async function runSandhiSandbox() {
  const text = document.getElementById("sandhiSandboxInput").value.trim();
  if (!text) return;
  const box = document.getElementById("sandhiSandboxResult");
  box.innerHTML = `<p class="muted">Running Viterbi phoneme-level Sandhi Vicchēda...</p>`;
  try {
    const resp = await fetch("/api/sandhi-split", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, session_id: CURRENT_SESSION_ID }),
    });
    const data = await resp.json();
    box.innerHTML = (data.lines || [])
      .map(
        (ln) => `
      <div class="verse-card" style="margin-bottom:8px;">
        <div style="font-size:0.86rem;color:var(--muted);"><b>Padacchēda Result:</b></div>
        <div class="telugu" style="font-size:1.05rem;font-weight:700;color:var(--accent);margin:4px 0 8px;">${esc(ln.padaccheda_line)}</div>
        ${makeTable(
          ["Surface Word", "Split Components", "Sandhi Rules", "Conf"],
          ln.tokens.map((t) => [
            `<b>${esc(t.surface)}</b>`,
            `<span style="color:var(--primary);font-weight:600;">${esc(t.formatted)}</span>`,
            esc((t.rules || []).join("; ") || "Unsplit"),
            t.confidence,
          ])
        )}
      </div>`
      )
      .join("");
  } catch (err) {
    box.innerHTML = `<p class="muted">Error: ${esc(err.message)}</p>`;
  }
}

// ---------------------------------------------------------------------------
// Tab 2: Basic Statistics, Zipf's Law & Heaps' Law
// ---------------------------------------------------------------------------

function buildZipfSvg(zipf) {
  const pts = zipf.points || [];
  if (pts.length < 2) return `<p class="muted">Not enough vocabulary to fit Zipf's law.</p>`;
  const W = 520, H = 240, pad = 42;
  const xs = pts.map((p) => Math.log10(p.rank));
  const ys = pts.map((p) => Math.log10(Math.max(p.observed, 0.5)));
  const yPred = pts.map((p) => Math.log10(Math.max(p.predicted, 0.5)));
  const maxX = Math.max(...xs, 0.5);
  const maxY = Math.max(...ys, ...yPred, 0.5);
  const minY = Math.min(...ys, ...yPred, 0);

  const sx = (v) => pad + (v / maxX) * (W - pad - 20);
  const sy = (v) => H - pad - ((v - minY) / Math.max(0.1, maxY - minY)) * (H - pad - 20);

  const linePts = pts.map((p, i) => `${sx(xs[i]).toFixed(1)},${sy(yPred[i]).toFixed(1)}`).join(" ");
  const dots = pts
    .map(
      (p, i) =>
        `<circle cx="${sx(xs[i]).toFixed(1)}" cy="${sy(ys[i]).toFixed(1)}" r="3.2" fill="#1d3557"><title>Rank ${p.rank}: ${esc(p.word)} (${p.observed})</title></circle>`
    )
    .join("");

  return `
    <svg class="svg-chart" viewBox="0 0 ${W} ${H}">
      <line x1="${pad}" y1="${H - pad}" x2="${W - 15}" y2="${H - pad}" stroke="#94a3b8"/>
      <line x1="${pad}" y1="15" x2="${pad}" y2="${H - pad}" stroke="#94a3b8"/>
      <polyline fill="none" stroke="#b83b2a" stroke-width="2" stroke-dasharray="4,3" points="${linePts}"/>
      ${dots}
      <text x="${W / 2}" y="${H - 8}" text-anchor="middle" font-size="11" fill="#475569">log₁₀(Rank)</text>
      <text x="14" y="${H / 2}" transform="rotate(-90 14 ${H / 2})" text-anchor="middle" font-size="11" fill="#475569">log₁₀(Frequency)</text>
      <text x="${W - 20}" y="26" text-anchor="end" font-size="11" font-weight="600" fill="#b83b2a">α = ${zipf.alpha} · R² = ${zipf.r_squared}</text>
    </svg>`;
}

function buildHeapsSvg(heaps) {
  const pts = heaps.points || [];
  if (pts.length < 2) return `<p class="muted">Not enough tokens to plot Heaps' law.</p>`;
  const W = 520, H = 240, pad = 44;
  const maxX = Math.max(...pts.map((p) => p.tokens), 1);
  const maxY = Math.max(...pts.map((p) => Math.max(p.observed_types, p.predicted_types)), 1);
  const sx = (v) => pad + (v / maxX) * (W - pad - 20);
  const sy = (v) => H - pad - (v / maxY) * (H - pad - 20);

  const obsLine = pts.map((p) => `${sx(p.tokens).toFixed(1)},${sy(p.observed_types).toFixed(1)}`).join(" ");
  const predLine = pts.map((p) => `${sx(p.tokens).toFixed(1)},${sy(p.predicted_types).toFixed(1)}`).join(" ");

  return `
    <svg class="svg-chart" viewBox="0 0 ${W} ${H}">
      <line x1="${pad}" y1="${H - pad}" x2="${W - 15}" y2="${H - pad}" stroke="#94a3b8"/>
      <line x1="${pad}" y1="15" x2="${pad}" y2="${H - pad}" stroke="#94a3b8"/>
      <polyline fill="none" stroke="#1d3557" stroke-width="2.5" points="${obsLine}"/>
      <polyline fill="none" stroke="#c6862e" stroke-width="2" stroke-dasharray="4,3" points="${predLine}"/>
      <text x="${W / 2}" y="${H - 8}" text-anchor="middle" font-size="11" fill="#475569">Tokens (N)</text>
      <text x="14" y="${H / 2}" transform="rotate(-90 14 ${H / 2})" text-anchor="middle" font-size="11" fill="#475569">Unique Types V(N)</text>
      <text x="${W - 20}" y="26" text-anchor="end" font-size="11" font-weight="600" fill="#c6862e">V(N) = ${heaps.K}·N^${heaps.beta} · R² = ${heaps.r_squared}</text>
    </svg>`;
}

function renderTab2Statistics(st) {
  const ov = st.overview;
  document.getElementById("tab-2").innerHTML = `
    <div class="card">
      <h3>Per-Canto / Section Comparative Statistics</h3>
      ${makeTable(
        ["Canto", "Title", "Verses", "Lines", "Tokens", "Types", "TTR", "Hapax", "Avg W-Akṣaras", "Dvitva", "Samyuktākṣara"],
        st.per_canto.map((c) => [
          c.canto_num,
          `<b>${esc(c.title)}</b>`,
          c.verses, c.lines, c.tokens, c.types, c.ttr, c.hapax_count,
          c.avg_word_aksharas, c.dvitva_count, c.samyuktakshara_count,
        ])
      )}
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Zipf's Law Fit (Rank–Frequency Power Law)</h3>
        ${buildZipfSvg(st.zipf)}
      </div>
      <div class="card">
        <h3>Heaps' Law (Vocabulary Growth Curve)</h3>
        ${buildHeapsSvg(st.heaps)}
      </div>
    </div>

    <div class="grid-3">
      <div class="card">
        <h3>Word Length Distribution (Akṣaras)</h3>
        ${makeBars(st.distributions.word_length_aksharas.map(([k, v]) => ({ label: `${k} akṣaras`, value: v })))}
      </div>
      <div class="card">
        <h3>Dvitvākṣara (Geminate Conjuncts — Total ${ov.dvitva_count})</h3>
        ${makeTable(
          ["Dvitva", "Count", "%"],
          st.frequency_tables.dvitva.slice(0, 20).map((x) => [`<b>${esc(x.item)}</b>`, x.count, `${x.pct}%`])
        )}
      </div>
      <div class="card">
        <h3>Samyuktākṣara (Heterogeneous Conjuncts — Total ${ov.samyuktakshara_count})</h3>
        ${makeTable(
          ["Conjunct", "Count", "%"],
          st.frequency_tables.samyuktakshara.slice(0, 20).map((x) => [`<b>${esc(x.item)}</b>`, x.count, `${x.pct}%`])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Top Consonants Frequency</h3>
        ${makeTable(
          ["Consonant", "Count", "%"],
          st.frequency_tables.consonants.slice(0, 25).map((x) => [`<b>${esc(x.item)}</b>`, x.count, `${x.pct}%`])
        )}
      </div>
      <div class="card">
        <h3>Top Syllables (Akṣaras) Frequency</h3>
        ${makeTable(
          ["Akṣara", "Count", "%"],
          st.frequency_tables.aksharas.slice(0, 25).map((x) => [`<b>${esc(x.item)}</b>`, x.count, `${x.pct}%`])
        )}
      </div>
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Tab 3: Lexical Resources
// ---------------------------------------------------------------------------

function buildDispersionSvg(items) {
  const top = (items || []).slice(0, 12);
  if (!top.length) return `<p class="muted">No dispersion data.</p>`;
  const W = 720, rowH = 24, leftW = 140, H = top.length * rowH + 28;
  const rows = top
    .map((it, idx) => {
      const y = 16 + idx * rowH;
      const ticks = (it.relative_positions || [])
        .map((pos) => {
          const x = leftW + pos * (W - leftW - 20);
          return `<line x1="${x.toFixed(1)}" y1="${y - 7}" x2="${x.toFixed(1)}" y2="${y + 7}" stroke="#b83b2a" stroke-width="2"/>`;
        })
        .join("");
      return `
        <text x="${leftW - 8}" y="${y + 4}" text-anchor="end" font-size="12" fill="#1d3557">${esc(it.word)} (${it.count})</text>
        <line x1="${leftW}" y1="${y}" x2="${W - 20}" y2="${y}" stroke="#e2dcd0" stroke-width="1"/>
        ${ticks}`;
    })
    .join("");
  return `<svg class="svg-chart" viewBox="0 0 ${W} ${H}">${rows}</svg>`;
}

function renderTab3Lexical(lex) {
  const hasPada = lex.padaccheda_frequency_list && lex.padaccheda_frequency_list.length > 0;
  document.getElementById("tab-3").innerHTML = `
    <div class="card">
      <h3>Interactive KWIC Concordancer (Pre-Processed via Sandhi Vicchēda / Padacchēda)</h3>
      <div class="search-bar">
        <select id="kwicMode">
          <option value="padaccheda" selected>Padacchēda (Post-Sandhi-Split — Recommended)</option>
          <option value="surface">Raw Surface Tokens (Unsplit)</option>
        </select>
        <input type="text" id="kwicQuery" placeholder="Enter Telugu word or morpheme (e.g., ధర్మ, అమృత, అంభోజ, పాలన, సుమతీ, వేమ)..." />
        <button class="btn btn-primary btn-sm" onclick="runKwicSearch()">Search KWIC</button>
      </div>
      <div id="kwicResults">
        ${makeTable(
          ["Address", "Left Context", "Keyword", "Right Context", "Source Surface Token"],
          lex.kwic_sample.slice(0, 30).map((k) => [
            `<code>${esc(k.address)}</code>`,
            `<span style="text-align:right;display:block;">${esc(k.left)}</span>`,
            `<b style="color:var(--accent);">${esc(k.keyword)}</b>`,
            esc(k.right),
            k.was_from_split ? `<span class="badge badge-warn">${esc(k.surface_token)}</span>` : esc(k.surface_token || k.keyword),
          ])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>${hasPada ? "Padacchēda (Sandhi-Split) Word Frequency List" : "Word Frequency List"}</h3>
        ${hasPada
          ? makeTable(
              ["Rank", "Morpheme / Word", "ISO 15919", "Total", "From Split", "Per 1,000", "Sample Surface"],
              lex.padaccheda_frequency_list.slice(0, 100).map((w) => [
                w.rank, `<b>${esc(w.word)}</b>`, esc(w.iso15919),
                w.count, w.from_sandhi_split > 0 ? `<span class="badge badge-info">${w.from_sandhi_split}</span>` : "0",
                w.per_1000, esc(w.sample_surface),
              ])
            )
          : makeTable(
              ["Rank", "Word", "ISO 15919", "POS", "Count", "Per 1,000", "Cum. %"],
              lex.frequency_list.slice(0, 100).map((w) => [
                w.rank, `<b>${esc(w.word)}</b>`, esc(w.iso15919),
                `<span class="badge badge-neutral">${esc(w.pos)}</span>`,
                w.count, w.per_1000, `${w.cumulative_pct}%`,
              ])
            )}
      </div>
      <div class="card">
        <h3>Surface Word Frequency &amp; Lemma Dictionary Skeleton</h3>
        ${makeTable(
          ["Lemma", "POS", "Etymology", "Total", "Attested Forms"],
          lex.lemma_list.slice(0, 100).map((l) => [
            `<b>${esc(l.lemma)}</b>`,
            `<span class="badge badge-info">${esc(l.pos)}</span>`,
            esc(l.etymology),
            l.total_count,
            esc(l.attested_forms.slice(0, 5).map((f) => `${f.form}(${f.count})`).join(", ")),
          ])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Padacchēda Index Verborum (Telugu Alphabetical Order — Post-Sandhi)</h3>
        ${makeTable(
          ["Word", "ISO 15919", "Freq", "Locations", "Surface Forms"],
          (lex.padaccheda_index_verborum || lex.index_verborum).slice(0, 120).map((x) => [
            `<b>${esc(x.word)}</b>`, esc(x.iso15919), x.count,
            esc(x.addresses.slice(0, 6).join(", ")),
            esc((x.surface_forms || [x.word]).slice(0, 3).join(", ")),
          ])
        )}
      </div>
      <div class="card">
        <h3>Reverse Index (Sorted by Word Endings — Rhyme &amp; Suffix Study)</h3>
        ${makeTable(
          ["Word", "Ending", "ISO 15919", "Freq", "Sample Address"],
          lex.reverse_index.slice(0, 120).map((x) => [
            `<b>${esc(x.word)}</b>`, `<code>${esc(x.reversed_ending)}</code>`, esc(x.iso15919), x.count, `<code>${esc(x.sample_address)}</code>`,
          ])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Lexical Dispersion Plot &amp; Measures (Juilland's D · Gries' DP)</h3>
      ${buildDispersionSvg(lex.dispersion.items)}
      <div style="margin-top:12px;">
        ${makeTable(
          ["Word", "Count", "Juilland's D (1=even)", "Gries' DP (0=even)", "Section Counts"],
          lex.dispersion.items.slice(0, 40).map((d) => [
            `<b>${esc(d.word)}</b>`, d.count, d.juilland_d, d.gries_dp, esc(d.section_counts.join(" / ")),
          ])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>First &amp; Last Attestation Positions</h3>
        ${makeTable(
          ["Word", "Count", "First Addr", "Last Addr", "Span %"],
          lex.attestations.slice(0, 80).map((a) => [
            `<b>${esc(a.word)}</b>`, a.count, `<code>${esc(a.first_address)}</code>`, `<code>${esc(a.last_address)}</code>`, `${a.span_pct}%`,
          ])
        )}
      </div>
      <div class="card">
        <h3>Hapax &amp; Rare Words (For Lexicographers)</h3>
        ${makeTable(
          ["Word", "Category", "Address", "Context"],
          lex.hapax_rare.slice(0, 80).map((h) => [
            `<b>${esc(h.word)}</b>`, esc(h.category), `<code>${esc(h.address)}</code>`, esc(h.context),
          ])
        )}
      </div>
    </div>
  `;
}

async function runKwicSearch() {
  const q = document.getElementById("kwicQuery").value.trim();
  if (!q || !CURRENT_SESSION_ID) return;
  const win = parseInt(document.getElementById("kwicWindow").value, 10) || 4;
  const usePada = document.getElementById("kwicMode").value === "padaccheda";
  const resp = await fetch("/api/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: CURRENT_SESSION_ID,
      query: q,
      mode: "kwic",
      window: win,
      use_padaccheda: usePada,
    }),
  });
  const data = await resp.json();
  document.getElementById("kwicResults").innerHTML =
    `<p class="muted" style="margin-bottom:6px;">Found <b>${data.count}</b> ${usePada ? "Padacchēda (sandhi-split)" : "surface"} concordance hits for "${esc(q)}".</p>` +
    makeTable(
      ["Address", "Left Context", "Keyword", "Right Context", "Source Surface Token"],
      (data.results || []).map((k) => [
        `<code>${esc(k.address)}</code>`,
        `<span style="text-align:right;display:block;">${esc(k.left)}</span>`,
        `<b style="color:var(--accent);">${esc(k.keyword)}</b>`,
        esc(k.right),
        k.was_from_split ? `<span class="badge badge-warn">${esc(k.surface_token)}</span>` : esc(k.surface_token || k.keyword),
      ])
    );
}

// ---------------------------------------------------------------------------
// Tab 4: Collocations & Usage
// ---------------------------------------------------------------------------

function buildNetworkSvg(graph, titleColor = "#1d3557") {
  const nodes = (graph.nodes || []).slice(0, 26);
  const nodeIds = new Set(nodes.map((n) => n.id));
  const edges = (graph.edges || []).filter((e) => nodeIds.has(e.source) && nodeIds.has(e.target)).slice(0, 50);
  if (!nodes.length) return `<p class="muted">Not enough co-occurring items for a network graph.</p>`;

  const W = 640, H = 340, cx = W / 2, cy = H / 2, rx = 225, ry = 130;
  const pos = {};
  nodes.forEach((n, i) => {
    const ang = (2 * Math.PI * i) / nodes.length - Math.PI / 2;
    pos[n.id] = { x: cx + rx * Math.cos(ang), y: cy + ry * Math.sin(ang) };
  });

  const maxW = Math.max(...edges.map((e) => e.weight), 1);
  const edgeSvg = edges
    .map((e) => {
      const a = pos[e.source], b = pos[e.target];
      const sw = 1 + (e.weight / maxW) * 3.5;
      return `<line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}" stroke="#cbd5e1" stroke-width="${sw.toFixed(1)}"><title>${esc(e.source)} ↔ ${esc(e.target)} (w=${e.weight})</title></line>`;
    })
    .join("");

  const maxC = Math.max(...nodes.map((n) => n.count), 1);
  const nodeSvg = nodes
    .map((n) => {
      const p = pos[n.id];
      const r = 6 + (n.count / maxC) * 10;
      const lbl = n.label.length > 18 ? n.label.slice(0, 17) + "…" : n.label;
      return `
        <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${r.toFixed(1)}" fill="${titleColor}" opacity="0.88"><title>${esc(n.label)} (${n.count})</title></circle>
        <text x="${p.x.toFixed(1)}" y="${(p.y - r - 3).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#1e293b">${esc(lbl)}</text>`;
    })
    .join("");

  return `<svg class="svg-chart" viewBox="0 0 ${W} ${H}">${edgeSvg}${nodeSvg}</svg>`;
}

function renderTab4Collocations(col) {
  document.getElementById("tab-4").innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>Collocation Association Scores (PMI, Log-Likelihood G², t-score, Dice)</h3>
        ${makeTable(
          ["Bigram", "Count", "PMI", "LLR (G²)", "t-score", "Dice"],
          col.collocation_scores.slice(0, 50).map((c) => [
            `<b>${esc(c.bigram)}</b>`, c.count, c.pmi, c.llr, c.t_score, c.dice,
          ])
        )}
      </div>
      <div class="card">
        <h3>Word Association Co-Occurrence Graph</h3>
        ${buildNetworkSvg(col.association_graph, "#1d3557")}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Recurring Formulaic Phrases &amp; Epithets (Nityavākyas)</h3>
        ${makeTable(
          ["Phrase", "Len", "Count", "Verses"],
          col.formulaic_phrases.map((f) => [
            `<b>${esc(f.phrase)}</b>`, f.length, f.count, esc(f.verses.join(", ")),
          ])
        )}
      </div>
      <div class="card">
        <h3>Repeated Verses / Lines (Refrains, Makuṭam, Internal Borrowings)</h3>
        ${makeTable(
          ["Type", "Sim", "Count", "Line Text", "Addresses"],
          col.repeated_lines.map((r) => [
            `<span class="badge badge-warn">${esc(r.type)}</span>`,
            r.similarity, r.count, esc(r.text_a), esc(r.addresses.join(", ")),
          ])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Live Left / Right Neighbor &amp; Semantic Embedding Inspector</h3>
      <div class="search-bar">
        <input type="text" id="neighborWord" placeholder="Enter exact Telugu word (e.g., వేమ, సుమతీ, ధర్మము, రాముడు)..." />
        <button class="btn btn-primary btn-sm" onclick="lookupNeighbors()">Inspect Neighbors</button>
      </div>
      <div id="neighborOut">
        ${makeTable(
          ["Word", "Count", "Top Left Neighbors", "Top Right Neighbors"],
          col.neighbor_profiles.slice(0, 20).map((p) => [
            `<b>${esc(p.word)}</b>`, p.count,
            esc(p.left_neighbors.slice(0, 4).map((x) => `${x.word}(${x.count})`).join(", ")),
            esc(p.right_neighbors.slice(0, 4).map((x) => `${x.word}(${x.count})`).join(", ")),
          ])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Auto-Extracted Usage Examples</h3>
      ${makeTable(
        ["Word", "Freq", "Attested Contexts"],
        col.usage_examples.slice(0, 40).map((u) => [
          `<b>${esc(u.word)}</b>`,
          u.count,
          u.examples.map((e) => `<div><code>${esc(e.address)}</code> ${esc(e.line)}</div>`).join(""),
        ])
      )}
    </div>
  `;
}

async function lookupNeighbors() {
  const w = document.getElementById("neighborWord").value.trim();
  if (!w || !CURRENT_SESSION_ID) return;
  const resp = await fetch(`/api/neighbors?session_id=${CURRENT_SESSION_ID}&word=${encodeURIComponent(w)}`);
  const data = await resp.json();
  const c = data.collocational;
  const emb = data.embedding_neighbors || [];
  document.getElementById("neighborOut").innerHTML = `
    <div class="grid-3">
      <div><h4>Left Collocates of "${esc(w)}" (${c.count}×)</h4>${makeTable(["Word", "Count", "PMI"], c.left_neighbors.map((x) => [esc(x.word), x.count, x.pmi]))}</div>
      <div><h4>Right Collocates of "${esc(w)}"</h4>${makeTable(["Word", "Count", "PMI"], c.right_neighbors.map((x) => [esc(x.word), x.count, x.pmi]))}</div>
      <div><h4>Embedding Nearest Neighbors (Subword+PPMI)</h4>${makeTable(["Word", "Cosine Sim"], emb.map((x) => [esc(x.word), x.similarity]))}</div>
    </div>`;
}

// ---------------------------------------------------------------------------
// Tab 5: Morphology & Syntax
// ---------------------------------------------------------------------------

function renderTab5Morphology(m) {
  document.getElementById("tab-5").innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>POS Distribution</h3>
        ${makeBars(m.pos_distribution.map((p) => ({ label: p.pos, value: p.count, display: `${p.count} (${p.pct}%)` })))}
      </div>
      <div class="card">
        <h3>Kāraka &amp; Case Role Usage</h3>
        ${makeTable(
          ["Kāraka Role", "Count", "Examples"],
          m.karaka_usage.map((k) => [`<b>${esc(k.karaka)}</b>`, k.count, esc(k.examples.join(", "))])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Sandhi Splitting (Classical Telugu &amp; Sanskrit Rules)</h3>
        ${makeTable(
          ["Attested Word", "Proposed Split", "Sandhi Rule", "Conf", "Addr"],
          m.sandhi_splits.map((s) => [
            `<b>${esc(s.word)}</b>`,
            `<span style="color:var(--accent);font-weight:600;">${esc(s.split)}</span>`,
            esc(s.rule),
            s.confidence,
            `<code>${esc(s.address)}</code>`,
          ])
        )}
      </div>
      <div class="card">
        <h3>Compound (Samāsa) Decomposition</h3>
        ${makeTable(
          ["Compound Word", "Decomposition", "Samāsa Type", "Addr"],
          m.compound_decompositions.map((c) => [
            `<b>${esc(c.word)}</b>`,
            `<span style="color:var(--primary);font-weight:600;">${esc(c.decomposition)}</span>`,
            `<span class="badge badge-info">${esc(c.samasa_type)}</span>`,
            `<code>${esc(c.address)}</code>`,
          ])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Inflection Tables per Lemma (Vibhakti, Number, Person, Tense)</h3>
        ${makeTable(
          ["Lemma", "POS", "Total", "Inflected Forms & Features"],
          m.inflection_tables.slice(0, 60).map((t) => [
            `<b>${esc(t.lemma)}</b>`,
            esc(t.pos),
            t.total,
            t.forms
              .slice(0, 6)
              .map((f) => `<span class="badge badge-neutral">${esc(f.form)} [${esc(f.vibhakti)} · ${esc(f.tense)}] (${f.count})</span>`)
              .join(" "),
          ])
        )}
      </div>
      <div class="card">
        <h3>Verb Form Inventory &amp; Suffixes</h3>
        ${makeBars(m.verb_form_summary.map((v) => ({ label: v.category, value: v.count })))}
        <div style="margin-top:10px;">
          ${makeTable(
            ["Verb Form", "Lemma", "Category", "Tense", "Addr"],
            m.verb_form_inventory.slice(0, 60).map((v) => [
              `<b>${esc(v.word)}</b>`, esc(v.lemma), esc(v.category), esc(v.tense), `<code>${esc(v.address)}</code>`,
            ])
          )}
        </div>
      </div>
    </div>

    <div class="card">
      <h3>SOV Dependency Parses (CoNLL-U Preview — First 20 Lines)</h3>
      ${makeTable(
        ["Line Addr", "Text", "Dependency Arcs (id:form ← head[deprel])"],
        m.dependency_parses.slice(0, 20).map((d) => [
          `<code>${esc(d.address)}</code>`,
          esc(d.text),
          d.arcs.map((a) => `<span class="badge badge-neutral">${a.id}:${esc(a.form)}→${a.head}[${esc(a.deprel)}]</span>`).join(" "),
        ])
      )}
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Tab 6: Etymology & Register
// ---------------------------------------------------------------------------

function renderTab6Etymology(et) {
  const s = et.summary;
  document.getElementById("tab-6").innerHTML = `
    <div class="card">
      <h3>Register Profile: <span style="color:var(--accent);">${esc(s.register_profile)}</span></h3>
      ${makeBars([
        { label: "Tatsama (Sanskrit)", value: s.tatsama_pct, display: `${s.tatsama_count} (${s.tatsama_pct}%)` },
        { label: "Tadbhava (Nativized Skt/Prakrit)", value: s.tadbhava_pct, display: `${s.tadbhava_count} (${s.tadbhava_pct}%)` },
        { label: "Dēśya (Native Telugu/Dravidian)", value: s.desya_pct, display: `${s.desya_count} (${s.desya_pct}%)` },
        { label: "Anyadēśya (External Loans)", value: s.anyadesya_pct, display: `${s.anyadesya_count} (${s.anyadesya_pct}%)` },
      ], 100)}
    </div>

    <div class="card">
      <h3>Sanskrit vs. Native Vocabulary Ratio per Canto / Section</h3>
      ${makeTable(
        ["Canto", "Section Title", "Tokens", "Tatsama %", "Tadbhava %", "Dēśya %", "Anyadēśya %", "Skt : Native Ratio"],
        et.per_canto.map((c) => [
          c.canto_num, `<b>${esc(c.title)}</b>`, c.tokens,
          `${c.tatsama_pct}%`, `${c.tadbhava_pct}%`, `${c.desya_pct}%`, `${c.anyadesya_pct}%`,
          `<b>${c.sanskrit_to_native_ratio}</b>`,
        ])
      )}
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Archaic Classical Forms (Dropped in Modern Telugu)</h3>
        ${makeTable(
          ["Archaic Form", "Modern", "Features", "Count", "Addresses"],
          et.archaic_forms.map((a) => [
            `<b>${esc(a.word)}</b>`, esc(a.modern_equivalent), esc(a.features.join("; ")), a.count, esc(a.addresses.slice(0, 4).join(", ")),
          ])
        )}
      </div>
      <div class="card">
        <h3>Loanword List (Tracked by Source Language &amp; Period)</h3>
        ${makeTable(
          ["Word", "Stratum", "Source Language", "Period", "Note", "Count"],
          et.loanword_list.map((l) => [
            `<b>${esc(l.word)}</b>`,
            `<span class="badge badge-warn">${esc(l.stratum)}</span>`,
            esc(l.source_language), esc(l.period), esc(l.note), l.count,
          ])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Etymologically Classified Vocabulary</h3>
      ${makeTable(
        ["Word", "ISO 15919", "Stratum", "Source Language", "Linguistic Basis", "Count"],
        et.classified_vocabulary.slice(0, 120).map((w) => [
          `<b>${esc(w.word)}</b>`, esc(w.iso15919),
          `<span class="badge ${w.stratum === "tatsama" ? "badge-info" : w.stratum === "desya" ? "badge-pass" : "badge-warn"}">${esc(w.stratum)}</span>`,
          esc(w.source_language), esc(w.reason), w.count,
        ])
      )}
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Tab 7: Prosody & Poetics (Chandassu)
// ---------------------------------------------------------------------------

function renderTab7Prosody(pr) {
  const timelineHtml = pr.meter_timeline
    .map((t) => {
      const col = METER_COLORS[t.meter] || "#475569";
      return `<div class="timeline-pill" style="background:${col};" title="Verse ${esc(t.address)} · ${esc(t.meter)} (${esc(t.telugu_meter)}) · Yati:${t.yati_status} Prāsa:${t.prasa_status}">
        ${esc(t.address)} · ${esc(t.meter)}
      </div>`;
    })
    .join("");

  const scansHtml = pr.verse_scans
    .map((vs) => {
      const yBadge = vs.yati_summary.status === "PASS" ? "badge-pass" : vs.yati_summary.status === "VIOLATION" ? "badge-fail" : "badge-neutral";
      const pBadge = vs.prasa_summary.status === "PASS" ? "badge-pass" : vs.prasa_summary.status === "VIOLATION" ? "badge-fail" : "badge-neutral";
      return `
        <div class="verse-card">
          <div class="verse-card-head">
            <div>
              <b>Verse ${esc(vs.address)}</b> ·
              <span class="badge badge-info">${esc(vs.detected_meter)} (${esc(vs.telugu_meter)})</span>
              <span class="badge badge-neutral">Conf ${(vs.confidence * 100).toFixed(0)}%</span>
              ${vs.declared_meter ? `<span class="muted">Declared: ${esc(vs.declared_meter)}</span>` : ""}
            </div>
            <div>
              <span class="badge ${yBadge}">Yati: ${esc(vs.yati_summary.status)}</span>
              <span class="badge ${pBadge}">Prāsa: ${esc(vs.prasa_summary.status)}</span>
            </div>
          </div>
          <div class="muted" style="margin-bottom:6px;">${esc(vs.prasa_summary.detail)}</div>
          ${vs.lines
            .map(
              (ln) => `
            <div style="margin:6px 0;padding:6px 8px;background:#fff;border-radius:6px;border:1px solid #ede7d8;">
              <div class="telugu" style="font-size:0.95rem;"><code>${esc(ln.address)}</code> ${esc(ln.text)}</div>
              <div style="font-size:0.78rem;color:var(--muted);margin-top:3px;">
                <b>Gaṇas:</b> ${esc(ln.ganas.join(" | "))} ·
                <b>Weights (${ln.akshara_count} akṣ / ${ln.matra_count} m):</b> <code>${esc(ln.weights)}</code> ·
                <b>Yati:</b> <span class="badge ${ln.yati_ok === true ? "badge-pass" : ln.yati_ok === false ? "badge-fail" : "badge-neutral"}">${esc(ln.yati_detail)}</span>
              </div>
            </div>`
            )
            .join("")}
        </div>`;
    })
    .join("");

  document.getElementById("tab-7").innerHTML = `
    <div class="card">
      <h3>Meter Timeline Across Cantos</h3>
      <div class="meter-timeline">${timelineHtml}</div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Meter Distribution</h3>
        ${makeBars(pr.meter_distribution.map((m) => ({ label: m.meter, value: m.count, display: `${m.count} (${m.pct}%)` })))}
      </div>
      <div class="card">
        <h3>Per-Canto Meter Profile</h3>
        ${makeTable(
          ["Canto", "Title", "Verses", "Dominant Meter", "Breakdown"],
          pr.per_canto_meters.map((c) => [
            c.canto_num, `<b>${esc(c.title)}</b>`, c.verse_count, esc(c.dominant_meter),
            esc(c.meters.map((x) => `${x.meter}: ${x.count}`).join(", ")),
          ])
        )}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Anuprāsa (Alliteration &amp; Sound Pattern Detection)</h3>
        ${makeTable(
          ["Address", "Type", "Sound", "Count", "Line"],
          pr.anuprasa.map((a) => [`<code>${esc(a.address)}</code>`, esc(a.type), `<b>${esc(a.sound)}</b>`, a.count, esc(a.line)])
        )}
      </div>
      <div class="card">
        <h3>Antyaprāsa &amp; Rhyme Patterns</h3>
        ${makeTable(
          ["Verse", "Rhyme Scheme", "Line Endings"],
          pr.antyaprasa.map((r) => [`<code>${esc(r.address)}</code>`, `<span class="badge badge-info">${esc(r.scheme)}</span>`, esc(r.endings.join(" / "))])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Verse-by-Verse Chandassu Scansion, Gaṇas, Yati &amp; Prāsa Audit</h3>
      ${scansHtml}
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Tab 8: Stylometry & Comparison
// ---------------------------------------------------------------------------

function renderTab8Stylometry(st) {
  const bd = st.burrows_delta;
  const deltaTable =
    bd.labels && bd.labels.length >= 2
      ? makeTable(
          ["Segment", ...bd.labels],
          bd.matrix.map((row, i) => [
            `<b>${esc(bd.labels[i])}</b>`,
            ...row.map((v) => {
              const bg = v === 0 ? "#f1f5f9" : v < 0.8 ? "#dcfce7" : v < 1.3 ? "#fef9c3" : "#fee2e2";
              return `<span style="display:block;padding:2px 6px;border-radius:4px;background:${bg};text-align:center;">${v}</span>`;
            }),
          ])
        )
      : `<p class="muted">Add a second canto or comparison text to compute Burrows' Delta distance matrix.</p>`;

  const inter = st.intertextual_links;
  const interHtml = inter
    ? `
      <p class="muted" style="margin-bottom:10px;">
        Comparing <b>${esc(inter.label_a)}</b> (${inter.vocab_a} types) vs. <b>${esc(inter.label_b)}</b> (${inter.vocab_b} types):
        <b>${inter.shared_types}</b> shared types · Jaccard = <b>${inter.jaccard_similarity}</b> · Dice = <b>${inter.dice_similarity}</b>
      </p>
      <div class="grid-2">
        <div>
          <h4>Shared Multi-Word Phrases</h4>
          ${makeTable(
            ["Phrase", "Len", "Count A", "Count B"],
            inter.shared_phrases.map((p) => [`<b>${esc(p.phrase)}</b>`, p.length, p.count_a, p.count_b])
          )}
        </div>
        <div>
          <h4>Shared Sanskrit / ISO-15919 Stem Parallels</h4>
          ${makeTable(
            ["Stem (ISO)", "Form A", "Form B"],
            inter.sanskrit_or_stem_parallels.map((c) => [`<code>${esc(c.stem_iso)}</code>`, esc(c.form_a), esc(c.form_b)])
          )}
        </div>
      </div>`
    : `<p class="muted">Provide a second text (via "+ Compare Second Text") or multiple cantos to analyze intertextual parallels.</p>`;

  document.getElementById("tab-8").innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>Heuristic Classical Poetic Tradition Affinity</h3>
        <p class="muted" style="margin-bottom:10px;">Based on Tatsama %, average word length, function-word density, and Vṛtta vs. Upajāti ratio.</p>
        ${makeBars(st.stylistic_attribution.map((a) => ({ label: a.tradition, value: a.affinity_pct, display: `${a.affinity_pct}%` })), 100)}
      </div>
      <div class="card">
        <h3>Burrows' Delta Distance Matrix (Lower = Closer Style)</h3>
        ${deltaTable}
        ${
          bd.clusters && bd.clusters.length
            ? `<div style="margin-top:10px;"><b>Agglomerative Clustering Steps:</b><ul>${bd.clusters
                .map((c) => `<li>${esc(c.left)} ∪ ${esc(c.right)} (Δ = ${c.distance})</li>`)
                .join("")}</ul></div>`
            : ""
        }
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Function-Word &amp; MFW Profile</h3>
        ${makeTable(
          ["Word", "Count", "Per 1,000", "Type"],
          st.mfw_profile.map((w) => [
            `<b>${esc(w.word)}</b>`, w.count, w.per_1000,
            w.is_function ? `<span class="badge badge-info">Function</span>` : `<span class="badge badge-neutral">Content</span>`,
          ])
        )}
      </div>
      <div class="card">
        <h3>Vocabulary Overlap &amp; Jaccard Similarity</h3>
        ${makeTable(
          ["Segment A", "Segment B", "Shared Types", "Jaccard", "Dice"],
          st.pairwise_overlap.map((p) => [esc(p.segment_a), esc(p.segment_b), p.shared_types, p.jaccard, p.dice])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Keyness Analysis (Log-Likelihood G² &amp; Chi-Square χ²)</h3>
      ${st.keyness
        .map(
          (k) => `
        <div style="margin-bottom:14px;">
          <h4>${esc(k.target)} vs. ${esc(k.reference)}</h4>
          ${makeTable(
            ["Word", "Target Count", "Ref Count", "Log-Likelihood (G²)", "Chi-Square (χ²)", "Effect"],
            k.keywords.slice(0, 15).map((w) => [
              `<b>${esc(w.word)}</b>`, w.count_target, w.count_reference, w.log_likelihood, w.chi_square,
              `<span class="badge ${w.effect.includes("+") ? "badge-pass" : "badge-warn"}">${esc(w.effect)}</span>`,
            ])
          )}
        </div>`
        )
        .join("")}
    </div>

    <div class="card">
      <h3>Intertextual Links &amp; Parallel Passages</h3>
      ${interHtml}
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Tab 9: Semantic & Thematic Resources
// ---------------------------------------------------------------------------

function renderTab9Semantics(sem) {
  document.getElementById("tab-9").innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>Named Entities &amp; Alias Clusters (Characters, Deities, Places)</h3>
        ${makeTable(
          ["Canonical Entity", "Type", "Mentions", "Attested Aliases / Epithets"],
          sem.named_entities.map((e) => [
            `<b>${esc(e.canonical_name)}</b>`,
            `<span class="badge badge-info">${esc(e.entity_type)}</span>`,
            e.count,
            esc(e.aliases.map((a) => `${a.form}(${a.count})`).join(", ")),
          ])
        )}
      </div>
      <div class="card">
        <h3>Character &amp; Entity Co-Occurrence Network</h3>
        ${buildNetworkSvg(sem.character_network, "#b83b2a")}
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Semantic Fields (Thematic Lexicon Grouping)</h3>
        ${makeBars(sem.semantic_fields.map((f) => ({ label: f.field, value: f.total_mentions, display: `${f.total_mentions} (${f.pct_corpus}%)` })))}
        <div style="margin-top:10px;">
          ${makeTable(
            ["Semantic Field", "Top Attested Words"],
            sem.semantic_fields
              .filter((f) => f.total_mentions > 0)
              .map((f) => [`<b>${esc(f.field)}</b>`, esc(f.top_words.map((w) => `${w.word}(${w.count})`).join(", "))])
          )}
        </div>
      </div>
      <div class="card">
        <h3>Navarasa Sentiment / Aesthetic Mood Tagging (Experimental)</h3>
        ${makeBars(sem.navarasa.overall_distribution.map((r) => ({ label: r.rasa, value: r.verses, display: `${r.verses} (${r.pct}%)` })))}
        <div style="margin-top:10px;">
          ${makeTable(
            ["Verse", "Dominant Rasa", "Matched Lexical Cues"],
            sem.navarasa.per_verse.map((v) => [
              `<code>${esc(v.address)}</code>`, `<b>${esc(v.dominant_rasa)}</b>`, esc(v.cues.join(", ") || "—"),
            ])
          )}
        </div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Topic Model per Canto (${esc(sem.topic_model.method)})</h3>
        ${makeTable(
          ["Topic", "Top Classical Telugu Keywords"],
          (sem.topic_model.topics || []).map((t) => [
            `<span class="badge badge-info">Topic ${t.topic_id}</span>`,
            esc(t.top_words.map((w) => w.word).join(" · ")),
          ])
        )}
        <div style="margin-top:10px;">
          ${makeTable(
            ["Canto", "Dominant Topic", "Topic Weight Distribution"],
            (sem.topic_model.canto_topic_distributions || []).map((c) => [
              `<b>${esc(c.title)}</b>`, `Topic ${c.dominant_topic}`, esc(c.weights.join(" / ")),
            ])
          )}
        </div>
      </div>
      <div class="card">
        <h3>Classical Word Embeddings (${esc(sem.word_embeddings.method)})</h3>
        ${makeTable(
          ["Target Word", "Nearest Morphological &amp; Contextual Neighbors"],
          sem.word_embeddings.nearest_neighbors.map((n) => [
            `<b>${esc(n.word)}</b>`,
            esc(n.neighbors.map((x) => `${x.word} (${x.similarity})`).join(", ")),
          ])
        )}
      </div>
    </div>

    <div class="card">
      <h3>Alaṅkāra (Figure-of-Speech) Candidates — Upamā, Rūpaka, Utprēkṣā, Yamaka</h3>
      ${makeTable(
        ["Address", "Alaṅkāra Candidate", "Pattern Cue", "Line Context"],
        sem.alankara_candidates.map((a) => [
          `<code>${esc(a.address)}</code>`,
          `<span class="badge badge-warn">${esc(a.alankara)}</span>`,
          `<b>${esc(a.cue)}</b>`,
          esc(a.line),
        ])
      )}
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Tab 10: Reference, Search Lab, Word Cloud, Glossary & Verse Table
// ---------------------------------------------------------------------------

function renderTab10Reference(ref, prosody) {
  const maxC = Math.max(...(ref.word_cloud_data || []).map((w) => w.count), 1);
  const cloudColors = ["#1d3557", "#b83b2a", "#2d6a4f", "#b07d2b", "#6a4c93", "#2a6f97"];
  const cloudHtml = (ref.word_cloud_data || [])
    .map((w, idx) => {
      const sz = 14 + Math.round((w.count / maxC) * 26);
      const col = cloudColors[idx % cloudColors.length];
      return `<span class="cloud-word" style="font-size:${sz}px;color:${col};" title="${esc(w.word)} (${esc(w.iso15919)}) — ${w.count}×" onclick="quickSearchWord('${esc(w.word)}')">${esc(w.word)}</span>`;
    })
    .join("");

  document.getElementById("tab-10").innerHTML = `
    <div class="card">
      <h3>Multi-Modal Classical Telugu Search Lab (Inverted Index: ${ref.inverted_index_size} terms)</h3>
      <div class="search-bar">
        <select id="searchMode">
          <option value="wildcard">Wildcard (*, ?)</option>
          <option value="regex">Regular Expression (Regex)</option>
          <option value="fuzzy">Fuzzy Edit Distance</option>
          <option value="exact">Exact Match (Telugu / ISO)</option>
          <option value="meter">Search by Chandassu Meter</option>
          <option value="rhyme">Search by Rhyme / Ending</option>
          <option value="prasa">Search by Prāsa Consonant</option>
        </select>
        <input type="text" id="searchQuery" placeholder="Try: *రామ*, ^ధర్మ, sumati (fuzzy), Kanda (meter), ము (rhyme), ర (prāsa)..." />
        <label style="font-size:0.82rem;"><input type="checkbox" id="onlyViolations" /> Violations only (Meter)</label>
        <button class="btn btn-primary btn-sm" onclick="runMultiSearch()">Search</button>
      </div>
      <div id="multiSearchResults"><p class="muted">Select a mode above and enter a query (or click any word in the Word Cloud below).</p></div>
    </div>

    <div class="card">
      <h3>Interactive Classical Telugu Word Cloud (Click a word to search)</h3>
      <div class="word-cloud">${cloudHtml}</div>
    </div>

    <div class="card">
      <h3>Verse-by-Verse Scholarly Edition Table (With Editable Translation Slot)</h3>
      ${makeTable(
        ["Addr", "Meter &amp; Checks", "Original Telugu", "ISO 15919 Transliteration", "Word / Sandhi Split", "Rasa &amp; Translation Slot"],
        ref.verse_table.map((v) => [
          `<code>${esc(v.address)}</code>`,
          `<div><b>${esc(v.detected_meter)}</b></div><div class="muted">${esc(v.telugu_meter)}</div><div><span class="badge ${v.yati_status === "PASS" ? "badge-pass" : v.yati_status === "VIOLATION" ? "badge-fail" : "badge-neutral"}">Y:${esc(v.yati_status)}</span> <span class="badge ${v.prasa_status === "PASS" ? "badge-pass" : v.prasa_status === "VIOLATION" ? "badge-fail" : "badge-neutral"}">P:${esc(v.prasa_status)}</span></div>`,
          `<div style="white-space:pre-line;">${esc(v.original)}</div>`,
          `<div style="white-space:pre-line;font-size:0.8rem;">${esc(v.iso15919)}</div>`,
          `<div style="white-space:pre-line;font-size:0.8rem;color:var(--primary);">${esc(v.word_split)}</div>`,
          `<div class="muted" style="margin-bottom:4px;">${esc(v.dominant_rasa)}</div><input class="trans-input" type="text" value="" placeholder="Enter scholarly translation / vyākhyāna..." />`,
        ])
      )}
    </div>

    <div class="card">
      <h3>Auto-Derived Classical Glossary / Dictionary</h3>
      ${makeTable(
        ["Headword", "ISO 15919", "POS", "Etymology", "Freq", "Attested Forms", "Gloss / Meaning", "Citations"],
        ref.glossary.slice(0, 120).map((g) => [
          `<b>${esc(g.headword)}</b>`, esc(g.iso15919), esc(g.pos), esc(g.etymology), g.frequency,
          esc(g.attested_forms), esc(g.meaning), `<code>${esc(g.citations)}</code>`,
        ])
      )}
    </div>
  `;
}

function quickSearchWord(word) {
  document.getElementById("searchMode").value = "exact";
  document.getElementById("searchQuery").value = word;
  runMultiSearch();
}

async function runMultiSearch() {
  if (!CURRENT_SESSION_ID) return;
  const mode = document.getElementById("searchMode").value;
  const query = document.getElementById("searchQuery").value.trim();
  const onlyViolations = document.getElementById("onlyViolations").checked;

  const resp = await fetch("/api/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: CURRENT_SESSION_ID,
      query,
      mode,
      max_distance: 2,
      only_violations: onlyViolations,
    }),
  });
  const data = await resp.json();
  const box = document.getElementById("multiSearchResults");

  if (mode === "meter") {
    box.innerHTML =
      `<p class="muted" style="margin-bottom:6px;">Matched <b>${data.count}</b> verses.</p>` +
      makeTable(
        ["Address", "Detected Meter", "Confidence", "Yati", "Prāsa", "First Line"],
        (data.results || []).map((v) => [
          `<code>${esc(v.address)}</code>`,
          `<b>${esc(v.detected_meter)}</b> (${esc(v.telugu_meter)})`,
          `${(v.confidence * 100).toFixed(0)}%`,
          esc(v.yati_summary.status),
          esc(v.prasa_summary.status),
          esc(v.lines[0] ? v.lines[0].text : ""),
        ])
      );
  } else if (mode === "rhyme" || mode === "prasa") {
    box.innerHTML =
      `<p class="muted" style="margin-bottom:6px;">Matched <b>${data.count}</b> items.</p>` +
      makeTable(
        ["Address", "Match Type", "Matched Unit", "Line"],
        (data.results || []).map((h) => [
          `<code>${esc(h.address)}</code>`,
          esc(h.match_type || mode),
          `<b>${esc(h.matched_unit || h.word || "")}</b>`,
          esc(h.line || ""),
        ])
      );
  } else {
    box.innerHTML =
      `<p class="muted" style="margin-bottom:6px;">Matched <b>${data.count}</b> occurrences.</p>` +
      makeTable(
        ["Address", "Word", "ISO 15919", "POS", "Context Line"],
        (data.results || []).map((h) => [
          `<code>${esc(h.address)}</code>`,
          `<b>${esc(h.word)}</b>${h.edit_distance !== undefined ? ` <span class="badge badge-warn">d=${h.edit_distance}</span>` : ""}`,
          esc(h.iso15919),
          esc(h.pos),
          esc(h.line),
        ])
      );
  }
}
