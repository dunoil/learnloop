// LearnLoop library rankings demo. All numbers come from
// data/ranking_demo.json (fetched over HTTP, or embedded in
// ranking-data.js as a file:// fallback). Scoring itself lives in
// ranking-core.js; this file only renders the page.
(function () {
  "use strict";

  var TABS = ["primary", "secondary", "tertiary", "combined"];
  var TAB_LABELS = {
    primary: "Primary",
    secondary: "Secondary",
    tertiary: "Tertiary",
    combined: "Combined"
  };

  var state = { data: null, source: "", rankBy: "priority", activeTab: "combined" };

  function el(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function isNum(v) { return typeof v === "number" && isFinite(v); }
  function fmt(v, digits) {
    if (!isNum(v)) return "No data";
    var d = digits == null ? 2 : digits;
    return v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function fmtInt(v) {
    if (!isNum(v)) return "No data";
    return Math.round(v).toLocaleString("en-US");
  }
  function fmtUsd(v) {
    if (!isNum(v)) return "No data";
    return "$" + Math.round(v).toLocaleString("en-US");
  }

  function bandClass(band) {
    if (band === "High") return "pill-high priority-high";
    if (band === "Medium") return "pill-medium priority-medium";
    return "pill-low";
  }

  function levelPill(computed) {
    return '<span class="level-pill">' + esc(computed.level_label) + "</span>";
  }

  function verifyBadge(computed) {
    var cls = computed.verification === "verified" ? "verify-badge verified" : "verify-badge";
    return '<span class="' + cls + '">' + esc(String(computed.verification)) + "</span>";
  }

  function scoreCell(value) {
    var shown = fmt(value, 1);
    var width = isNum(value) ? Math.max(0, Math.min(100, value)) : 0;
    return '<span class="score-cell"><span class="score-track" aria-hidden="true">' +
      '<span class="score-fill" style="width:' + width.toFixed(1) + '%"></span></span>' +
      "<span>" + esc(shown) + "</span></span>";
  }

  function priorityCell(computed) {
    return '<span class="pill ' + bandClass(computed.priority_band) + '">' +
      esc(computed.priority_band) + "</span> " + esc(fmt(computed.priority_score, 1));
  }

  function rowHtml(computed) {
    var band = String(computed.priority_band).toLowerCase();
    return "<tr class=\"priority-" + esc(band) + "\">" +
      '<td class="ranking-rank">' + esc(String(computed.rank)) + "</td>" +
      '<td class="institution-cell"><button class="institution-link" data-institution-id="' +
        esc(computed.id) + '">' + esc(computed.name) + "</button>" +
        '<span class="institution-meta">' + levelPill(computed) + verifyBadge(computed) + "</span></td>" +
      '<td class="numeric">' + esc(fmtInt(computed.learners)) + "</td>" +
      '<td class="numeric">' + esc(fmt(computed.books_per_learner, 2)) + "</td>" +
      '<td class="numeric">' + esc(fmt(computed.condition_pct, 1)) + "%</td>" +
      '<td class="numeric">' + esc(fmt(computed.utilisation_pct, 1)) + "%</td>" +
      '<td class="numeric">' + scoreCell(computed.library_score) + "</td>" +
      '<td class="priority-cell">' + priorityCell(computed) + "</td>" +
      '<td class="numeric">' + esc(fmtUsd(computed.estimated_cost_usd)) + "</td>" +
      '<td class="action-cell">' + esc(computed.top_action) + "</td>" +
      "</tr>";
  }

  function tableHtml(caption, rows) {
    return '<div class="table-wrap"><table class="ranking-table">' +
      "<caption class=\"muted\">" + esc(caption) + "</caption>" +
      "<thead><tr>" +
      '<th scope="col">Rank</th><th scope="col">Institution</th>' +
      '<th scope="col" class="numeric">Learners</th>' +
      '<th scope="col" class="numeric">Books / learner</th>' +
      '<th scope="col" class="numeric">Condition</th>' +
      '<th scope="col" class="numeric">Utilisation</th>' +
      '<th scope="col" class="numeric">Library score</th>' +
      '<th scope="col">Priority</th>' +
      '<th scope="col" class="numeric">Request (USD)</th>' +
      "<th scope=\"col\">Top action</th>" +
      "</tr></thead><tbody>" +
      rows.map(rowHtml).join("") +
      "</tbody></table></div>";
  }

  function rankCaption(tab, count) {
    var scope = tab === "combined"
      ? "all thirty institutions across levels"
      : "the ten " + TAB_LABELS[tab].toLowerCase() + " institutions";
    var order = state.rankBy === "library"
      ? "ranked by library score, strongest first"
      : "ranked by sponsorship priority, highest need first";
    return TAB_LABELS[tab] + " table: " + count + " institutions, " + order +
      " (" + scope + ", normalized 0 to 100 scales).";
  }

  function computedById(id) {
    return state.data.institutions
      .map(function (inst) { return window.LearnLoopRanking.computeInstitution(inst, state.data); })
      .filter(function (computed) { return computed.id === id; })[0] || null;
  }

  function detailsHtml(computed) {
    function stat(label, value) {
      return '<div class="dialog-stat"><p class="kpi-label">' + esc(label) +
        '</p><p class="kpi-value">' + esc(value) + "</p></div>";
    }
    var flags = (computed.data_quality_flags || []).map(function (flag) {
      return "<li>" + esc(flag) + "</li>";
    }).join("");
    var support = (computed.requested_support || []).map(function (item) {
      return "<li>" + esc(item) + "</li>";
    }).join("");

    return "<p class=\"muted\">" + esc(computed.level_label) + " - " +
      esc(computed.city) + ", " + esc(computed.state) + ", Nigeria - " +
      esc(computed.ownership) + ". Submitted " + esc(computed.submitted_on) +
      " by " + esc(computed.submitted_by_role) + ".</p>" +
      '<div class="dialog-grid">' +
      stat("Rank in current view", computed.rank ? String(computed.rank) : "Not ranked") +
      stat("Learners", fmtInt(computed.learners)) +
      stat("Library books", fmtInt(computed.library_books)) +
      stat("Books per learner", fmt(computed.books_per_learner, 2) +
        " (benchmark " + fmt(computed.benchmark_books_per_learner, 2) + ")") +
      stat("Condition in good repair", fmt(computed.condition_pct, 1) + "%") +
      stat("Borrowing utilisation", fmt(computed.utilisation_pct, 1) + "%" +
        " (target " + fmt(computed.benchmark_target_utilisation_pct, 0) + "%)") +
      stat("Library score", fmt(computed.library_score, 1) + " / 100") +
      stat("Sponsorship priority", computed.priority_band + " (" +
        fmt(computed.priority_score, 1) + " / 100)") +
      stat("Requested books", fmtInt(computed.requested_books)) +
      stat("Estimated cost", fmtUsd(computed.estimated_cost_usd)) +
      "</div>" +
      '<div class="dialog-section"><h3>Recommended action</h3><p>' +
      esc(computed.full_action) + "</p></div>" +
      '<div class="dialog-section"><h3>Requested support</h3><ul class="data-quality-list">' +
      support + "</ul></div>" +
      '<div class="dialog-section"><h3>Submission notes</h3><p>' +
      esc(computed.notes || "No notes supplied.") + "</p>" +
      "<p>Librarian: " + esc(computed.librarian || "Not reported") +
      ". Last inspection: " + esc(String(computed.last_inspection_year || "Not reported")) + ".</p></div>" +
      '<div class="dialog-section"><h3>Verification</h3><p>Level: ' +
      verifyBadge(computed) + "</p><p>" + esc(computed.verification_note || "") + "</p>" +
      "<h3>Data-quality flags</h3>" +
      '<ul class="data-quality-list">' + flags + "</ul></div>";
  }

  function openDetails(id) {
    var computed = computedById(id);
    if (!computed) return;
    var ranked = window.LearnLoopRanking.rankInstitutions(
      state.data.institutions, state.data, state.activeTab, state.rankBy
    );
    ranked.forEach(function (row) {
      if (row.id === id) computed.rank = row.rank;
    });
    el("details-title").textContent = computed.name;
    el("details-content").innerHTML = detailsHtml(computed);
    var dialog = el("details-dialog");
    if (typeof dialog.showModal === "function" && !dialog.open) {
      dialog.showModal();
    } else if (!dialog.open) {
      dialog.setAttribute("open", "");
    }
  }

  function renderSummary() {
    var summary = window.LearnLoopRanking.summarise(state.data.institutions, state.data);
    function kpi(label, value, sub) {
      return '<div class="kpi"><p class="kpi-label">' + esc(label) +
        '</p><p class="kpi-value">' + esc(value) + "</p>" +
        '<p class="kpi-sub">' + esc(sub) + "</p></div>";
    }
    el("ranking-summary").innerHTML =
      kpi("Institutions", fmtInt(summary.institutions), "10 per level, all demo records") +
      kpi("Learners covered", fmtInt(summary.learners), "aggregate enrolment, no learner-level data") +
      kpi("Library books", fmtInt(summary.library_books), "reported stock across all submissions") +
      kpi("Average books per learner", fmt(summary.average_books_per_learner, 2), "total books divided by total learners") +
      kpi("High priority", fmtInt(summary.high_priority), "priority score 71 or above") +
      kpi("Total requested support", fmtUsd(summary.requested_usd), "sum of all funding requests");
  }

  function renderTabs() {
    TABS.forEach(function (tab) {
      var rows = window.LearnLoopRanking.rankInstitutions(
        state.data.institutions, state.data, tab, state.rankBy
      );
      var button = el("tab-" + tab);
      var count = button.querySelector(".tab-count");
      if (count) count.textContent = "(" + rows.length + ")";
      button.setAttribute("aria-selected", tab === state.activeTab ? "true" : "false");
    });
  }

  function renderPanels() {
    var host = el("ranking-panels");
    host.innerHTML = TABS.map(function (tab) {
      var rows = window.LearnLoopRanking.rankInstitutions(
        state.data.institutions, state.data, tab, state.rankBy
      );
      var hidden = tab === state.activeTab ? "" : " hidden";
      return '<div id="panel-' + esc(tab) + '" class="tab-panel" role="tabpanel" ' +
        'aria-labelledby="tab-' + esc(tab) + '"' + hidden + ">" +
        tableHtml(rankCaption(tab, rows.length), rows) + "</div>";
    }).join("");
  }

  function renderMethod() {
    var benches = state.data.benchmarks;
    var weights = state.data.scoring.library_score_weights;
    var pri = state.data.scoring.priority_weights;
    var bands = state.data.scoring.priority_bands;
    function pct(x) { return Math.round(x * 100) + "%"; }
    el("method-content").innerHTML =
      "<p><strong>Library score (0 to 100, higher is stronger):</strong> collection " +
      esc(pct(weights.collection)) + " + condition " + esc(pct(weights.condition)) +
      " + utilisation " + esc(pct(weights.utilisation)) + " + digital " +
      esc(pct(weights.digital)) + ".</p>" +
      "<p><strong>Sponsorship priority (0 to 100, higher means greater need):</strong> textbook gap " +
      esc(pct(pri.textbook_gap)) + " + collection gap " + esc(pct(pri.collection_gap)) +
      " + condition gap " + esc(pct(pri.condition_gap)) + " + digital gap " +
      esc(pct(pri.digital_gap)) + ".</p>" +
      "<p><strong>Benchmarks:</strong> primary " + esc(fmt(benches.primary.books_per_learner, 2)) +
      " books per learner (target utilisation " +
      esc(fmt(benches.primary.target_utilisation_pct, 0)) + "%), secondary " +
      esc(fmt(benches.secondary.books_per_learner, 2)) + " (target " +
      esc(fmt(benches.secondary.target_utilisation_pct, 0)) + "%), tertiary " +
      esc(fmt(benches.tertiary.books_per_learner, 2)) + " (target " +
      esc(fmt(benches.tertiary.target_utilisation_pct, 0)) + "%).</p>" +
      "<p><strong>Priority bands:</strong> High " + esc(String(bands.high_min)) +
      "+, Medium " + esc(String(bands.medium_min)) + " to below " +
      esc(String(bands.high_min)) + ", Low below " + esc(String(bands.medium_min)) + ".</p>";
    el("rank-note").textContent = state.rankBy === "library"
      ? "Currently ranked by library score: strongest libraries first. Switch to sponsorship priority to see greatest need first."
      : "Currently ranked by sponsorship priority: greatest need first. Switch to library score to see the strongest libraries first.";
  }

  function renderQuality() {
    el("quality-caveat").textContent = state.data.real_data_caveat;
    el("submission-note").textContent = state.data.submission_note;
    el("verification-list").innerHTML = state.data.verification_levels.map(function (level) {
      var note = level === "demo"
        ? " - every record on this page; fictional and illustrative"
        : level === "self-reported"
        ? " - submitted by the institution, not yet checked"
        : level === "spot-checked"
        ? " - a sample of claims checked against evidence"
        : " - independently confirmed";
      return "<li><strong>" + esc(level) + "</strong>" + esc(note) + "</li>";
    }).join("");
    el("footer-demo").textContent = state.data.disclaimer;
    el("footer-method").textContent =
      "Library score: 35% collection, 25% condition, 20% utilisation, 20% digital. " +
      "Sponsorship priority: 35% textbook gap, 30% collection gap, 20% condition gap, 15% digital gap. " +
      "Benchmarks: primary 0.75, secondary 1.5, tertiary 8.0 books per learner; " +
      "target utilisation 55%, 50%, 45%. Bands: High 71+, Medium 40-70, Low below 40.";
    el("footer-generated").textContent = "Demo data generated " + state.data.generated +
      ". Source: app/data/ranking_demo.json, loaded via " + state.source + ".";
  }

  function renderAll() {
    renderSummary();
    renderTabs();
    renderPanels();
    renderMethod();
    renderQuality();
  }

  function activateTab(tab) {
    if (TABS.indexOf(tab) === -1) return;
    state.activeTab = tab;
    renderTabs();
    renderPanels();
  }

  function loadData() {
    function ready(data, source) {
      state.data = data;
      state.source = source;
      el("data-status").textContent = "Data loaded from " +
        (source === "fetch" ? "data/ranking_demo.json." : "the embedded file:// fallback.") +
        " 30 demo institutions.";
      renderAll();
    }
    fetch("data/ranking_demo.json").then(function (response) {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    }).then(function (data) {
      ready(data, "fetch");
    }).catch(function () {
      if (window.LEARNLOOP_RANKING_DATA) {
        ready(window.LEARNLOOP_RANKING_DATA, "fallback");
      } else {
        el("data-status").textContent =
          "Could not load ranking data. Serve the app/ folder over HTTP or keep ranking-data.js next to ranking.html.";
      }
    });
  }

  function init() {
    el("rank-by").addEventListener("change", function (event) {
      state.rankBy = event.target.value === "library" ? "library" : "priority";
      renderTabs();
      renderPanels();
      renderMethod();
    });

    TABS.forEach(function (tab) {
      el("tab-" + tab).addEventListener("click", function () { activateTab(tab); });
    });

    document.querySelector(".tabs").addEventListener("keydown", function (event) {
      var current = TABS.indexOf(state.activeTab);
      var next = null;
      if (event.key === "ArrowRight") next = TABS[(current + 1) % TABS.length];
      if (event.key === "ArrowLeft") next = TABS[(current + TABS.length - 1) % TABS.length];
      if (event.key === "Home") next = TABS[0];
      if (event.key === "End") next = TABS[TABS.length - 1];
      if (next) {
        event.preventDefault();
        activateTab(next);
        el("tab-" + next).focus();
      }
    });

    el("ranking-panels").addEventListener("click", function (event) {
      var target = event.target;
      if (target && target.getAttribute &&
          target.getAttribute("data-institution-id")) {
        openDetails(target.getAttribute("data-institution-id"));
      }
    });

    loadData();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
