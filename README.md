# LearnLoop

**Team 343 | 10Alytics Global Hackathon 2026 | Track: Education | SDG 12: Responsible Consumption and Production**

LearnLoop is an AI learning resource optimizer for education planners in Sub-Saharan Africa, with a focus on Nigeria and Ghana. It helps a country, ministry, or NGO planner see where learning materials are used well and where they are wasted, so scarce textbooks, devices, and printed resources reach the students and subjects that need them most.

## The problem

Many school systems in Sub-Saharan Africa operate with limited learning resources. Textbooks, devices, and printed materials are scarce, unevenly distributed, and often underused in some places while missing in others. A planner deciding where to send the next batch of materials has no shared, up to date view of what exists, what is being used, and where the gaps are, so purchasing, sharing, and reuse decisions are made without evidence. The result is waste in some places and shortage in others, and students lose learning time.

## The solution

LearnLoop combines a real model with a clear dashboard, built on the national education panel:

1. The planner picks a country and sees its key indicators, completion risk, and spending efficiency, all drawn from published World Bank WDI data.
2. The model estimates lower secondary completion and derives a risk score and an efficiency score from the national indicators.
3. The dashboard gives plain language reallocation recommendations, each with its evidence basis: share, reuse, repair, or buy only what is missing.

School-level intake, where each school records what it has and how often it is used, is the honest next step: it is not part of this build, and the country panel is the data the product runs on today.

The goal is responsible consumption: use what exists first, share what is idle, and buy only what the evidence shows is needed.

What comes next: the five-phase roadmap in `PROPOSAL.md` (Roadmap) takes LearnLoop from this country-level build to school-level inventory, an allocation engine, and measured impact, in that order.

## SDG 12 and the Education track

LearnLoop sits in the Education track and supports SDG 12, Responsible Consumption and Production, by reducing waste of learning materials and by making resource use more efficient in schools. It also supports learning outcomes, because better allocation means more students get access to the materials they need.

## Repository structure

```text
.
├── README.md               Project overview and setup
├── PROPOSAL.md             Full hackathon proposal
├── IMPACT.md               What we measure and how we measure it
├── LICENSE                 MIT License
├── .gitignore              Python, Node, data, and OS ignores
├── data/
│   ├── raw/                Source datasets as downloaded (see data/SOURCES.md)
│   └── processed/          Cleaned datasets used by the model
├── notebooks/              Analysis and modelling notebooks
├── src/                    Python source code for data prep and modelling
├── app/
│   ├── index.html          Dashboard entry point
│   ├── ranking.html        Library rankings demo page
│   ├── styles.css          Dashboard styles
│   ├── ranking.css         Rankings page styles
│   ├── app.js              Dashboard logic
│   ├── ranking.js          Rankings page rendering
│   ├── ranking-core.js     Shared ranking scoring engine (also tested in Node)
│   ├── ranking-data.js     Generated file:// fallback (do not edit by hand)
│   ├── generate_ranking_data_js.py  Regenerates ranking-data.js
│   ├── validate_ranking_demo.py     Validates the demo data contract
│   └── data/               Dashboard data files
├── model/                  Trained model artifacts and model card
├── docs/                   Supporting documentation
├── presentation/           Slide deck for the final presentation
└── video/                  Demo video and script
```

## How to run the notebook

Run in order: `notebooks/01_data_cleaning_eda.ipynb` (data cleaning and EDA), then `notebooks/02_model_development.ipynb` (model training, metrics, derived scores, impact estimates). Both execute end to end and verify the shipped artifacts.

1. Install dependencies into your environment: `pip install --user -r requirements.txt`, then run Jupyter from the repo root.
2. From `notebooks/`, run `jupyter nbconvert --to notebook --execute 01_data_cleaning_eda.ipynb --output 01_data_cleaning_eda.ipynb`, then the same for `02_model_development.ipynb`. The notebooks find the repository root automatically, so they also work when opened in Jupyter and run cell by cell.
3. The notebooks read `data/processed/` and `data/model_dataset.csv` and verify `model/metrics.json` and `app/data/model_outputs.json`.

## How to train the model

1. Install dependencies into your environment: `pip install --user -r requirements.txt`, then run Python from the repo root.
2. Run `python3 src/train_model.py` from the repository root. It loads `data/model_dataset.csv`, excludes the SSF aggregate from training, trains Ridge, RandomForestRegressor, and GradientBoostingRegressor, picks the best by test R2, and writes `model/learnloop_model.joblib`, `model/metrics.json`, and `model/feature_importance.csv`.
3. Run `python3 src/generate_outputs.py` to build the dashboard data file `app/data/model_outputs.json` (predictions, efficiency and risk scores, recommendations, and impact estimates for Nigeria and Ghana).
4. The notebooks in `notebooks/` reproduce the same pipeline and verify the shipped artifacts: run them in order, `01_data_cleaning_eda.ipynb` then `02_model_development.ipynb`.

## Model metrics

Measured from a real run of `src/train_model.py` (see `model/metrics.json` and the model card in `model/README.md`).

- Model type: RandomForestRegressor (300 trees, `random_state=42`), median imputation inside the pipeline; Ridge and GradientBoostingRegressor trained for comparison.
- Target: lower secondary completion rate, percent (`target_completion_lower_secondary`).
- Training panel: 106 rows from 12 countries (SSF aggregate excluded, 14 rows); random split `random_state=42`: 84 train, 22 test.
- Train R2: 0.9817
- Test R2: 0.8960
- Test MAE: 4.24 percentage points
- Test RMSE: 6.50 percentage points
- 5-fold cross-validated R2 (train split): 0.8823 +- 0.0986
- Out-of-time check (same pipeline trained on years up to 2020, tested on 2021 to 2024, 29 rows; see `model/time_split_metrics.json`): test R2 0.786, test MAE 8.52, test RMSE 11.07. The 0.896 test R2 is the random-split figure, where rows from the same country in adjacent years sit on both sides of the split. Model selection in this run used test R2; future runs should select by cross-validation instead.
- Baselines for comparison: Ridge test R2 0.7344, test MAE 7.11; GradientBoostingRegressor test R2 0.8925, test MAE 4.44.
- Top features: secondary gross enrolment 46.6%, GDP per capita 30.2%, primary completion 8.8%.
- Nigeria caveat: Nigeria contributes one training row (2010) only, so its recent-year prediction (36.26% completion, risk 63.74 High) is an out-of-sample extrapolation, labelled as such in `app/data/model_outputs.json`. Ghana's latest prediction (85.11%, risk 14.89 Low) is a measured 2024 value.

## How to open the dashboard locally

1. Open `app/index.html` directly in a browser, or serve the `app/` folder with a local static server, for example from inside `app/`: `python3 -m http.server 8765`, then open http://localhost:8765/.
2. The dashboard loads its data from `app/data/`.
3. The library rankings demo lives at `app/ranking.html` (linked from the dashboard nav and callout card); it loads `app/data/ranking_demo.json` with an embedded `ranking-data.js` fallback for `file://` use.

## Library rankings demo

`app/ranking.html` ranks 30 fictional Nigerian institution submissions (10 primary, 10 secondary, 10 tertiary) for funders comparing book and library sponsorship needs. Tabs run Primary, Secondary, Tertiary, Combined, with Combined open by default; ranking defaults to Sponsorship priority (highest need first) and can switch to Library score (strongest first).

Scores come from `app/data/ranking_demo.json` and are computed in `app/ranking-core.js`:

- Library score (0-100, higher is stronger): 35% collection (books per learner against the level benchmark), 25% condition, 20% utilisation, 20% digital.
- Sponsorship priority (0-100, higher means greater need): 35% textbook gap, 30% collection gap, 20% condition gap, 15% digital gap. Bands: High 71+, Medium 40 to below 71, Low below 40.
- Benchmarks: primary 0.75, secondary 1.5, tertiary 8.0 books per learner; target utilisation 55%, 50%, 45%. The combined table ranks on these normalized 0-100 scales, never on raw books per learner.

Every record is demo data: fictional names, illustrative figures, aggregate counts only. The page says so in a banner, a data-quality card (self-reported figures can be incomplete, outdated, inflated, or wrong; verify before funding), and a footer disclaimer. Funder routing is documented on the page: TETFund's mandate is tertiary education, while UBEC/SUBEB and LGEA channels serve basic education, so the combined table is a cross-level demo, not a single funding programme.

Verification before changing the demo data:

    python3 app/validate_ranking_demo.py
    python3 app/generate_ranking_data_js.py
    node --test tests/ranking-core.test.js tests/ranking-page-smoke.test.js

## GitHub Pages deployment

Live dashboard: https://dunoil.github.io/learnloop/ (verified returning HTTP 200 on 28 Nov 2026).

Deployment: the live dashboard is published from the `gh-pages` branch of the repo (the app contents at the branch root), at https://dunoil.github.io/learnloop/. The GitHub Pages API only accepts `/` or `/docs` as a source path, so publishing from `main` with source `/app` is not possible; the `gh-pages` branch is the deployment route. Refresh that branch from `app/` whenever the dashboard changes. The rankings demo ships the same way: `app/ranking.html` is served as `/ranking.html`, with `data/ranking_demo.json` and the `ranking-data.js` fallback alongside it.

## Data sources summary

All data sources are listed with their origin, licence, and access date in `data/SOURCES.md`. Headline figures (World Bank World Development Indicators, retrieved 28 Nov 2026, latest available value per country and indicator; full table in `data/DATA-SUMMARY.md`):

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Lower secondary completion | 44.23% (2010) | 85.11% (2024) | 44.36% (2023) |
| Primary completion | 70.16% (2010) | 97.50% (2024) | 68.91% (2024) |
| Children out of school, primary | 24.32% (2023) | 4.77% (2024) | No data |
| Government education spending, % of GDP | 0.32% (2023) | 2.91% (2022) | 3.26% (2023) |

## Demo video

`video/LearnLoop-Demo.mp4`: 66.10 seconds, 1280x720, H.264, 4,285,176 bytes. A real screen recording of the fixed dashboard (page-only capture, no browser chrome or address bar, of the same files served at https://dunoil.github.io/learnloop/; the live URL is shown on screen for the first 6 seconds, because the sandboxed recorder cannot reach external HTTPS), with voiceover, burned-in captions in the lower third, and a synthesized music bed. Voiceover script in `video/script.md`, captions in `video/captions.srt`. Measured loudness -15.32 LUFS integrated, true peak -0.76 dB. Tour: Nigeria KPIs and risk, switch to Ghana, charts, recommendations, switch back to Nigeria for the impact panel, and a closing view.

## Presentation deck

`presentation/LearnLoop-Team343-Deck.pdf`: 10 slides, source in `presentation/deck.html`.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for the full text.

## Team

Team 343, 10Alytics Global Hackathon 2026: Novia Idawati, Metro Smash, Anthony Ngmen-Maalo Dabortah.
