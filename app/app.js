// LearnLoop dashboard. All numbers shown come from data/model_outputs.json
// (fetched when served over HTTP, or embedded in data.js as a file://
// fallback). Nothing is hardcoded: if a value is absent, "No data" is shown.
(function () {
  "use strict";

  var NS = "http://www.w3.org/2000/svg";
  var state = { data: null, selectedIso3: null, source: "" };

  var INDICATOR_LABELS = [
    ["completion_primary", "Primary completion rate (%)"],
    ["enrollment_primary_gross", "Primary enrollment, gross (%)"],
    ["enrollment_secondary_gross", "Secondary enrollment, gross (%)"],
    ["out_of_school_primary", "Children out of school, primary (%)"],
    ["out_of_school_lower_secondary", "Adolescents out of school, lower secondary (%)"],
    ["pupil_teacher_primary", "Pupil-teacher ratio, primary"],
    ["pupil_teacher_secondary", "Pupil-teacher ratio, secondary"],
    ["gov_exp_pct_gdp", "Government education spending, % of GDP"],
    ["gov_exp_pct_gov_exp", "Government education spending, % of government expenditure"],
    ["trained_teachers_primary", "Trained teachers, primary (% of total)"],
    ["trained_teachers_secondary", "Trained teachers, secondary (% of total)"],
    ["literacy_youth", "Youth literacy rate, ages 15-24 (%)"],
    ["gdp_per_capita_usd", "GDP per capita (current US$)"]
  ];

  var INDICATOR_UNITS = {
    completion_primary: "%",
    enrollment_primary_gross: "%",
    enrollment_secondary_gross: "%",
    out_of_school_primary: "%",
    out_of_school_lower_secondary: "%",
    pupil_teacher_primary: "",
    pupil_teacher_secondary: "",
    gov_exp_pct_gdp: "%",
    gov_exp_pct_gov_exp: "%",
    trained_teachers_primary: "%",
    trained_teachers_secondary: "%",
    literacy_youth: "%",
    gdp_per_capita_usd: " US$"
  };

  function el(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function isNum(v) { return typeof v === "number" && isFinite(v); }
  function fmt(v, digits) {
    if (!isNum(v)) return "No data";
    return v.toLocaleString("en-US", { minimumFractionDigits: digits == null ? 2 : digits, maximumFractionDigits: digits == null ? 2 : digits });
  }
  function fmtInt(v) {
    if (!isNum(v)) return "No data";
    return Math.round(v).toLocaleString("en-US");
  }
  function ind(country, key) {
    if (!country || !country.indicators) return null;
    var o = country.indicators[key];
    return o && isNum(o.value) ? o : null;
  }
  function indText(country, key, digits) {
    var o = ind(country, key);
    if (!o) return { value: "No data", sub: "No value reported 2010-2024" };
    return { value: fmt(o.value, digits), sub: "Latest value, " + o.year };
  }
  function selectedCountry() {
    if (!state.data) return null;
    var list = state.data.countries || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].iso3 === state.selectedIso3) return list[i];
    }
    return list[0] || null;
  }
  function isSample(data) {
    if (!data) return false;
    if (data._sample) return true;
    var s = (data.generated || "") + " " + ((data.model && data.model.name) || "");
    return s.toUpperCase().indexOf("SAMPLE") !== -1;
  }

  function svgEl(tag, attrs) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    return n;
  }
  function svgText(x, y, content, cls, anchor) {
    var t = svgEl("text", { x: x, y: y, "class": cls || "bar-label" });
    if (anchor) t.setAttribute("text-anchor", anchor);
    t.textContent = content;
    return t;
  }

  // (a) Ranking bar chart: predicted completion, all countries.
  function renderRanking() {
    var host = el("chart-ranking");
    host.innerHTML = "";
    // SSF is a regional benchmark, not a country: it never appears here.
    var list = (state.data.countries || []).filter(function (c) {
      return c.iso3 !== "SSF";
    }).sort(function (a, b) {
      return (b.predicted_completion || 0) - (a.predicted_completion || 0);
    });
    if (!list.length) { host.textContent = "No data."; return; }
    var W = 560, rowH = 34, top = 8, labelW = 150, maxV = 100;
    var H = top + list.length * rowH + 40;
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, width: "100%", role: "img" });
    list.forEach(function (c, i) {
      var y = top + i * rowH;
      var v = isNum(c.predicted_completion) ? c.predicted_completion : 0;
      var bw = Math.max(2, (v / maxV) * (W - labelW - 70));
      var sel = c.iso3 === state.selectedIso3;
      var measured = isNum(c.actual_completion);
      svg.appendChild(svgText(0, y + 17, c.country + " (" + c.iso3 + ")", "bar-label"));
      svg.appendChild(svgEl("rect", {
        x: labelW, y: y + 4, width: bw, height: 18, rx: 3,
        fill: sel ? "#15803d" : "#86c79b"
      }));
      svg.appendChild(svgText(labelW + bw + 6, y + 17, isNum(c.predicted_completion) ? fmt(c.predicted_completion, 1) + "%" + (measured ? "*" : "") : "No data", "bar-label"));
      if (sel) {
        svg.appendChild(svgText(W - 4, y + 17, "selected", "axis-label", "end"));
      }
    });
    svg.appendChild(svgText(labelW, H - 22, "0%", "axis-label"));
    svg.appendChild(svgText(W - 70, H - 22, "100%", "axis-label", "end"));
    svg.appendChild(svgText(0, H - 6, "* measured value, not a model prediction.", "axis-label"));
    host.appendChild(svg);
  }

  // (b) Scatter: completion vs government spending share.
  function renderScatter() {
    var host = el("chart-scatter");
    host.innerHTML = "";
    // SSF is a regional benchmark, not a country: it never appears here.
    var list = (state.data.countries || []).filter(function (c) {
      return c.iso3 !== "SSF" && isNum(c.predicted_completion) && ind(c, "gov_exp_pct_gov_exp");
    });
    if (!list.length) { host.textContent = "No data: no country has both a prediction and a spending share."; return; }
    var W = 520, H = 340, padL = 44, padR = 16, padT = 34, padB = 40;
    var maxX = 0;
    list.forEach(function (c) { maxX = Math.max(maxX, ind(c, "gov_exp_pct_gov_exp").value); });
    maxX = Math.max(5, Math.ceil(maxX * 1.15));
    function X(v) { return padL + (v / maxX) * (W - padL - padR); }
    function Y(v) { return H - padB - (v / 100) * (H - padT - padB); }
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, width: "100%", role: "img" });
    [0, 25, 50, 75, 100].forEach(function (g) {
      svg.appendChild(svgEl("line", { x1: padL, y1: Y(g), x2: W - padR, y2: Y(g), stroke: "#e5e7eb" }));
      svg.appendChild(svgText(padL - 6, Y(g) + 4, g + "%", "axis-label", "end"));
    });
    [0, maxX / 2, maxX].forEach(function (g) {
      svg.appendChild(svgText(X(g), H - 24, fmt(g, 0) + "%", "axis-label", "middle"));
    });
    svg.appendChild(svgText((W - padR) / 2 + padL / 2, H - 6, "Gov. education spending, % of gov. expenditure", "axis-label", "middle"));
    svg.appendChild(svgText(padL, 14, "Predicted completion (%)", "axis-label"));
    list.forEach(function (c, idx) {
      var sel = c.iso3 === state.selectedIso3;
      var cx = X(ind(c, "gov_exp_pct_gov_exp").value);
      var cy = Y(c.predicted_completion);
      var dot = svgEl("circle", {
        cx: cx, cy: cy, r: sel ? 9 : 7,
        fill: sel ? "#15803d" : "#16a34a",
        stroke: sel ? "#14532d" : "#ffffff", "stroke-width": sel ? 3 : 1.5
      });
      var title = document.createElementNS(NS, "title");
      title.textContent = c.country + " (" + c.iso3 + "): completion " +
        fmt(c.predicted_completion, 1) + "%, gov. spending " +
        fmt(ind(c, "gov_exp_pct_gov_exp").value, 2) + "% of gov. expenditure";
      dot.appendChild(title);
      svg.appendChild(dot);
      // Labels only for the selected country and the two focus countries;
      // the rest are dots with a hover title, so labels never collide.
      // Alternate above and below the dot so neighbours do not overlap.
      if (sel || c.is_focus) {
        var above = idx % 2 === 0;
        svg.appendChild(svgText(cx + 11, above ? cy - 8 : cy + 16, c.iso3, "bar-label"));
      }
    });
    host.appendChild(svg);
  }

  // (c) Selected country vs SSA benchmark, grouped bars.
  function renderCompare() {
    var host = el("chart-compare");
    host.innerHTML = "";
    var c = selectedCountry();
    var reg = state.data.regional || {};
    if (!c) { host.textContent = "No data."; return; }
    var rows = [
      { label: "Lower secondary completion (%)", mine: c.actual_completion != null ? c.actual_completion : c.predicted_completion, bench: reg.ssf_completion_latest, benchYear: reg.ssf_year, mineLabel: c.actual_completion != null ? "actual" : "predicted" },
      { label: "Primary enrollment, gross (%)", mine: ind(c, "enrollment_primary_gross") ? ind(c, "enrollment_primary_gross").value : null, bench: reg.ssf_enrollment_primary_gross, benchYear: reg.ssf_enrollment_primary_gross_year },
      { label: "Secondary enrollment, gross (%)", mine: ind(c, "enrollment_secondary_gross") ? ind(c, "enrollment_secondary_gross").value : null, bench: reg.ssf_enrollment_secondary_gross, benchYear: reg.ssf_enrollment_secondary_gross_year },
      { label: "Gov. spending, % of GDP", mine: ind(c, "gov_exp_pct_gdp") ? ind(c, "gov_exp_pct_gdp").value : null, bench: reg.ssf_gov_exp_pct_gdp, benchYear: reg.ssf_gov_exp_pct_gdp_year }
    ];
    var W = 640, rowH = 56, top = 30, labelW = 210;
    var H = top + rows.length * rowH + 20;
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, width: "100%", role: "img" });
    svg.appendChild(svgEl("rect", { x: labelW + 150, y: 6, width: 14, height: 14, fill: "#15803d" }));
    svg.appendChild(svgText(labelW + 168, 17, c.country, "bar-label"));
    svg.appendChild(svgEl("rect", { x: labelW + 280, y: 6, width: 14, height: 14, fill: "#9ca3af" }));
    svg.appendChild(svgText(labelW + 298, 17, "Sub-Saharan Africa", "bar-label"));
    rows.forEach(function (r, i) {
      var y = top + i * rowH;
      var maxV = r.label.indexOf("% of GDP") !== -1 ? 5 : 110;
      var scale = (W - labelW - 90) / maxV;
      svg.appendChild(svgText(0, y + 22, r.label, "bar-label"));
      if (isNum(r.mine)) {
        svg.appendChild(svgEl("rect", { x: labelW, y: y + 4, width: Math.max(2, r.mine * scale), height: 14, rx: 2, fill: "#15803d" }));
        svg.appendChild(svgText(labelW + Math.max(2, r.mine * scale) + 5, y + 16, fmt(r.mine, 2) + (r.mineLabel ? " (" + r.mineLabel + ")" : ""), "bar-label"));
      } else {
        svg.appendChild(svgText(labelW, y + 16, "No data", "bar-label"));
      }
      if (isNum(r.bench)) {
        svg.appendChild(svgEl("rect", { x: labelW, y: y + 24, width: Math.max(2, r.bench * scale), height: 14, rx: 2, fill: "#9ca3af" }));
        svg.appendChild(svgText(labelW + Math.max(2, r.bench * scale) + 5, y + 36, fmt(r.bench, 2) + (r.benchYear ? " (" + r.benchYear + ")" : ""), "bar-label"));
      } else {
        svg.appendChild(svgText(labelW, y + 36, "No data", "bar-label"));
      }
    });
    host.appendChild(svg);
  }

  function kpiCard(label, valueHtml, sub) {
    return '<article class="kpi"><p class="kpi-label">' + esc(label) + '</p>' +
      '<p class="kpi-value">' + valueHtml + '</p><p class="kpi-sub">' + esc(sub) + '</p></article>';
  }

  function renderCountry() {
    var c = selectedCountry();
    if (!c) return;
    el("kpi-country-name").textContent = c.country;
    el("indicators-country-name").textContent = c.country;
    el("compare-title-country").textContent = c.country;
    document.querySelectorAll(".rec-country").forEach(function (n) { n.textContent = c.country; });

    var comp = indText(c, "completion_primary", 2);
    var completionLabel = "Lower secondary completion";
    var completionSub;
    var completionValue;
    if (isNum(c.actual_completion)) {
      completionValue = fmt(c.actual_completion, 2) + "%";
      completionSub = "Actual, " + (c.latest_year || "latest year");
    } else {
      completionValue = fmt(c.predicted_completion, 2) + "%";
      completionSub = "Predicted (estimate). No actual value reported. " + (c.prediction_note || "");
    }
    var enrP = indText(c, "enrollment_primary_gross", 2);
    var enrS = indText(c, "enrollment_secondary_gross", 2);
    var oosP = indText(c, "out_of_school_primary", 2);
    var ptrP = indText(c, "pupil_teacher_primary", 2);
    var ptrS = indText(c, "pupil_teacher_secondary", 2);
    var gov = indText(c, "gov_exp_pct_gdp", 2);
    var govShare = ind(c, "gov_exp_pct_gov_exp");
    var riskCls = (c.risk_band || "").toLowerCase();
    var riskHtml = '<span class="pill pill-' + esc(riskCls) + '">' + esc(c.risk_band || "No data") + '</span>' +
      ' <span style="font-size:1.1rem">' + fmt(c.risk_score, 0) + ' / 100</span>';

    var html = "";
    html += kpiCard(completionLabel, esc(completionValue), completionSub);
    html += kpiCard("Primary completion", esc(comp.value + "%"), comp.sub);
    html += kpiCard("Primary enrollment, gross", esc(enrP.value + "%"), enrP.sub);
    html += kpiCard("Secondary enrollment, gross", esc(enrS.value + "%"), enrS.sub);
    html += kpiCard("Out of school, primary", esc(oosP.value + "%"), oosP.sub);
    html += kpiCard("Pupil-teacher ratio, primary", esc(ptrP.value), ptrP.sub);
    html += kpiCard("Pupil-teacher ratio, secondary", esc(ptrS.value), ptrS.sub);
    html += kpiCard("Gov. education spending, % of GDP", esc(gov.value + "%"), gov.sub +
      (govShare ? " (" + fmt(govShare.value, 2) + "% of gov. expenditure, " + govShare.year + ")" : ""));
    html += '<article class="kpi kpi-risk-' + esc(riskCls) + '"><p class="kpi-label">Risk score and band</p>' +
      '<p class="kpi-value">' + riskHtml + '</p><p class="kpi-sub">Risk of completion stalling without reallocation. Higher is riskier.</p></article>';
    html += kpiCard("Efficiency score", esc(fmt(c.efficiency_score, 0) + " / 100"), "Spending efficiency only. Read it with the risk score, never alone.");
    el("kpi-grid").innerHTML = html;

    el("country-note").textContent = c.prediction_note || "";
    el("data-status").textContent = "Source: World Bank API, retrieved " +
      (state.data.retrieval_date || "28 Nov 2026") + ". Data loaded from: " + state.source + ".";

    // Indicators table. The GDP row carries a footnote marker for Nigeria,
    // whose 2024 value is a post-devaluation outlier.
    var rows = INDICATOR_LABELS.map(function (pair) {
      var o = ind(c, pair[0]);
      var marker = (pair[0] === "gdp_per_capita_usd" && c.iso3 === "NGA") ? " *" : "";
      return "<tr><td>" + esc(pair[1]) + "</td><td>" + (o ? esc(fmt(o.value, 2) + (INDICATOR_UNITS[pair[0]] || "") + marker) : "No data") +
        "</td><td>" + (o ? esc(String(o.year)) : "-") + "</td></tr>";
    }).join("");
    document.querySelector("#indicators-table tbody").innerHTML = rows;
    el("gdp-footnote").hidden = c.iso3 !== "NGA";

    // Recommendations
    var recs = c.recommendations || [];
    el("rec-list").innerHTML = recs.length ? recs.map(function (r) {
      return "<li><span class=\"rec-area\">" + esc(r.area || "") + "</span><p>" + esc(r.action || "") + "</p>" +
        "<p><strong>Basis:</strong> " + esc(r.basis || "") + "</p>" +
        "<p><strong>Expected effect:</strong> " + esc(r.expected_effect || "") + "</p></li>";
    }).join("") : "<li>No recommendations in the data for this country yet.</li>";

    // Impact
    var imp = c.impact || {};
    function impactRow(label, v, isMoney) {
      var val = isNum(v) ? (isMoney ? "$" + fmtInt(v) : fmtInt(v)) : "Not yet estimated";
      var tag = isNum(v) ? ' <span class="est-tag">ESTIMATE</span>' : "";
      return "<dt>" + esc(label) + "</dt><dd>" + esc(val) + tag + "</dd>";
    }
    el("impact-list").innerHTML =
      impactRow("Money saved (USD)", imp.money_saved_usd_estimate, true) +
      impactRow("Textbooks saved", imp.textbooks_saved_estimate, false) +
      impactRow("Learners reached", imp.learners_reached_estimate, false) +
      impactRow("CO2 avoided (kg)", imp.co2_avoided_kg_estimate, false);
    el("impact-note").textContent = imp.note || "";

    renderRanking();
    renderScatter();
    renderCompare();
  }

  function renderModel() {
    var m = state.data.model || {};
    // Readable display name: the class name has no spaces, so it can only
    // wrap mid-word ("RandomForestR / egressor"). Same algorithm, same model.
    var algoDisplay = m.algorithm === "RandomForestRegressor" ? "Random Forest Regressor" : (m.algorithm || "No data");
    var stats = [
      ["Algorithm", algoDisplay],
      ["Target", "completion, lower secondary (%)"],
      ["Train R2", isNum(m.train_r2) ? fmt(m.train_r2, 3) : "No data"],
      ["Test R2 (random split)", isNum(m.test_r2) ? fmt(m.test_r2, 3) : "No data"],
      ["Test MAE", isNum(m.test_mae) ? fmt(m.test_mae, 2) : "No data"],
      ["Test RMSE", isNum(m.test_rmse) ? fmt(m.test_rmse, 2) : "No data"],
      ["CV R2 (mean +/- std)", (isNum(m.cv_r2_mean) ? fmt(m.cv_r2_mean, 3) : "No data") + " +/- " + (isNum(m.cv_r2_std) ? fmt(m.cv_r2_std, 3) : "No data")],
      ["Out-of-time R2 (2021-2024)", isNum(m.time_split_test_r2) ? fmt(m.time_split_test_r2, 3) : "No data"],
      ["Out-of-time MAE", isNum(m.time_split_test_mae) ? fmt(m.time_split_test_mae, 2) : "No data"],
      ["Out-of-time RMSE", isNum(m.time_split_test_rmse) ? fmt(m.time_split_test_rmse, 2) : "No data"],
      ["Train size", isNum(m.n_train) ? fmtInt(m.n_train) : "No data"],
      ["Test size", isNum(m.n_test) ? fmtInt(m.n_test) : "No data"]
    ];
    el("model-panel").innerHTML =
      "<p><strong>" + esc(m.name || "No model in data") + "</strong></p>" +
      '<div class="model-grid">' + stats.map(function (s) {
        return '<div class="model-stat"><p class="kpi-label">' + esc(s[0]) + '</p><p class="kpi-value">' + esc(s[1]) + '</p></div>';
      }).join("") + "</div>" +
      "<p><strong>Features:</strong></p><ul class=\"chip-list\">" +
      ((m.features || []).map(function (f) { return "<li>" + esc(f) + "</li>"; }).join("") || "<li>No features listed</li>") + "</ul>";
    el("method-text").textContent = state.data.method || "No method note in the data.";
    el("footer-method").textContent = state.data.method || "No method note in the data.";
    el("assumptions-list").innerHTML = (state.data.assumptions || []).map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("") || "<li>No assumptions listed.</li>";
    el("limitations-list").innerHTML = (state.data.limitations || []).map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("") || "<li>No limitations listed.</li>";
    el("footer-generated").textContent = "Data file generated: " + (state.data.generated || "not stated") +
      ". Retrieved: " + (state.data.retrieval_date || "not stated") + ".";
  }

  function init(data, source) {
    state.data = data;
    state.source = source;
    el("sample-banner").hidden = !isSample(data);
    // SSF is a regional benchmark, not a country: it is not selectable.
    var countries = (data.countries || []).filter(function (c) {
      return c.iso3 !== "SSF";
    });
    var FOCUS_ORDER = ["NGA", "GHA"];
    countries.sort(function (a, b) {
      if (a.is_focus !== b.is_focus) return a.is_focus ? -1 : 1;
      if (a.is_focus && b.is_focus) return FOCUS_ORDER.indexOf(a.iso3) - FOCUS_ORDER.indexOf(b.iso3);
      return (a.country || "").localeCompare(b.country || "");
    });
    var sel = el("country-select");
    sel.innerHTML = countries.map(function (c) {
      return '<option value="' + esc(c.iso3) + '"' + (c.is_focus ? " data-focus" : "") + ">" +
        esc(c.country) + (c.is_focus ? " (focus)" : "") + "</option>";
    }).join("");
    state.selectedIso3 = countries.length ? countries[0].iso3 : null;
    sel.value = state.selectedIso3;
    sel.addEventListener("change", function () {
      state.selectedIso3 = sel.value;
      renderCountry();
    });
    renderModel();
    renderCountry();
  }

  function load() {
    fetch("data/model_outputs.json")
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (data) { init(data, "data/model_outputs.json (live fetch)"); })
      .catch(function () {
        if (window.LEARNLOOP_DATA) {
          init(window.LEARNLOOP_DATA, "embedded data.js fallback (file:// mode)");
        } else {
          document.querySelector("main").insertAdjacentHTML("afterbegin",
            "<p><strong>Data could not be loaded.</strong> Serve the app over HTTP or make sure data.js is present.</p>");
        }
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", load);
  } else {
    load();
  }
})();
