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
