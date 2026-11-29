# app/data

`model_outputs.json` is the single source of truth for the dashboard. Every
number on screen comes from this file; nothing is hardcoded in the HTML or JS.

Current status: SAMPLE file. It holds real World Bank indicator values for
Nigeria and Ghana only (from `data/DATA-SUMMARY.md`, retrieved 28 Nov 2026).
Predicted completion, risk and efficiency scores, model metrics,
recommendations and impact figures in it are placeholders, not model output.
The dashboard shows a SAMPLE DATA banner while this file is a sample.

When the real model file is ready, replace this file and regenerate the
embedded fallback with:

    python3 app/generate_data_js.py

That script writes `app/data.js` (`window.LEARNLOOP_DATA`) from this JSON so
the dashboard also works from `file://`, where `fetch()` of local JSON fails.

## Library rankings demo data

`ranking_demo.json` is the single source of truth for the library rankings
demo page (`app/ranking.html`). It holds 30 fictional Nigerian institution
submissions, 10 each for primary, secondary and tertiary, plus the scoring
weights and benchmarks the page reads at runtime:

- Library score: 35% collection, 25% condition, 20% utilisation, 20% digital.
- Sponsorship priority: 35% textbook gap, 30% collection gap, 20% condition
  gap, 15% digital gap. Bands: High 71+, Medium 40 to below 71, Low below 40.
- Benchmarks: primary 0.75, secondary 1.5, tertiary 8.0 books per learner;
  target utilisation 55%, 50%, 45%.

All records are demo data (`verification: "demo"`), with aggregate counts
only and no learner-level data. Validate and regenerate the embedded
fallback with:

    python3 app/validate_ranking_demo.py
    python3 app/generate_ranking_data_js.py

The second script writes `app/ranking-data.js`
(`window.LEARNLOOP_RANKING_DATA`) from this JSON so the rankings page also
works from `file://`. Scoring logic lives in `app/ranking-core.js` and is
covered by `tests/ranking-core.test.js` plus the page smoke test in
`tests/ranking-page-smoke.test.js` (run both with
`node --test tests/ranking-core.test.js tests/ranking-page-smoke.test.js`).
