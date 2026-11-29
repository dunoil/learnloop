# LearnLoop: Proposal

**Team 343 | 10Alytics Global Hackathon 2026 | Track: Education | SDG 12: Responsible Consumption and Production**

## Problem

Schools in Sub-Saharan Africa, with a focus on Nigeria and Ghana, face a persistent mismatch between learning resources and learning needs. Textbooks, devices, and printed materials are limited, and they are not always where they are needed most. Some classrooms hold resources that sit unused, while others go without. School leaders often lack a shared, up to date view of what exists, what is being used, and what is missing, so purchasing, sharing, and reuse decisions are made without evidence.

The problem is not only scarcity. It is also waste and misallocation: buying duplicates of what is already available, letting usable materials sit idle, and replacing items that could be repaired or shared. For schools with tight budgets, each wasted purchase is learning time lost for students.

## Evidence

All figures cited in this proposal come from `data/SOURCES.md`, which lists each source, its origin, its licence, and the date it was accessed. Data source: World Bank World Development Indicators (education series compiled from UNESCO Institute for Statistics data), retrieved 28 Nov 2026. Full table: `data/DATA-SUMMARY.md`.

The organizer-provided Education Track dataset (four CSVs linked from the dashboard Case Study tab, retrieved 29 Nov 2026, stored untouched in `data/provided/`) was cross-checked against the WDI panel. It carries no completion-rate series, so it cannot train or validate the model, and no figure in this proposal comes from it. It corroborates the findings: Learning-Adjusted Years of School, Nigeria 4.25 years (2017) to 5.04 (2020) against Ghana 5.70 to 5.96, the same direction as the completion gap; a real gender gap in Nigeria (primary net enrolment female 57-63% vs male 70-78% in the 2000s); and zero Nigeria rows in the out-of-school headcount file, one more Nigeria data gap.

| Indicator (latest value, with year) | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Lower secondary completion | 44.23% (2010) | 85.11% (2024) | 44.36% (2023) |
| Primary completion | 70.16% (2010) | 97.50% (2024) | 68.91% (2024) |
| Primary enrolment, gross | 89.59% (2023) | 100.97% (2024) | 97.10% (2024) |
| Secondary enrolment, gross | 46.89% (2023) | 75.72% (2024) | 45.91% (2024) |
| Children out of school, primary | 24.32% (2023) | 4.77% (2024) | No data |
| Pupil-teacher ratio, primary | 37.55 (2010) | 26.99 (2019) | 37.36 (2018) |
| Trained teachers, primary | 62.18% (2018) | 89.33% (2024) | 68.82% (2022) |
| Government education spending, % of GDP | 0.32% (2023) | 2.91% (2022) | 3.26% (2023) |
| Government education spending, % of government expenditure | 2.98% (2024) | 13.18% (2022) | 15.38% (2024) |
| Youth literacy | 81.36% (2024) | 91.51% (2021) | 78.98% (2024) |

Three facts shape the solution. First, Nigeria reports only 44.23% lower secondary completion and has reported no value since 2010, while 24.32% of primary-age children were out of school in 2023, so the resource gap is large and the data gap is real. Second, Nigeria spends only 0.32% of GDP on education (2023) against 3.26% for the region, so the binding constraint is using a small budget well, not only spending more. Third, Ghana shows the same indicators can move: 85.11% lower secondary completion and 97.50% primary completion in 2024, with 89.33% of primary teachers trained. The gap between the two focus countries is the opportunity LearnLoop targets: reallocation of existing resources toward the measured gaps.

Data gaps are stated plainly. Nigeria has no reported secondary net enrolment, no expenditure per student, and no lower secondary out-of-school rate for 2010 to 2024. Several series are stale (Nigeria pupil-teacher ratios stop in 2010, Ghana pupil-teacher ratios stop in 2019). No figure in this proposal is estimated or filled; every value above is the latest non-null value returned by the World Bank API.

## Solution

LearnLoop is an AI learning resource optimizer. It gives a country, ministry, or NGO planner a clear answer to three questions: where do learning resources stand, where are they wasted or missing, and what should be reallocated next.

The product has three parts:

1. **Data:** the published national education panel (World Bank WDI, education series compiled from UNESCO UIS data), 13 countries, years 2010 to 2024, with every value carrying its year.
2. **Model:** an analysis that predicts lower secondary completion, derives a risk score and an efficiency score, and flags surplus and shortage against the regional median.
3. **Dashboard:** a plain language view for the planner showing gaps, surplus, and recommended next steps: share, reuse, repair, or buy only what is missing.

School-level intake, where each school records what it has and how often it is used, is the honest next step: it is not part of this build. LearnLoop does not ask planners to buy new systems or hardware. It works with the published data that already exists, and it prioritises using what exists before recommending any purchase.

## How LearnLoop works

End to end flow, as built:

1. Data is fetched from the World Bank API by `fetch_data.py` (no key, free) and stored untouched in `data/raw/`, then cleaned into the tidy panel in `data/processed/` and the modelling panel `data/model_dataset.csv` (120 country-years with a non-missing target).
2. `src/train_model.py` trains the completion model (RandomForestRegressor, 300 trees, test R2 0.8960) and writes `model/learnloop_model.joblib` and `model/metrics.json`.
3. `src/generate_outputs.py` derives, for each of the 13 countries and the regional aggregate, a predicted completion rate, a risk score (100 minus predicted completion), an efficiency score (outcome per unit of spending, log scaled against peers), and rule-based reallocation recommendations triggered when a latest indicator sits on the weak side of the SSA median. It writes `app/data/model_outputs.json`, the single source of truth for the dashboard.
4. The dashboard (`app/`) loads that file and shows, per country, KPI cards, three charts, the recommendation list, the impact estimates, and the model panel with metrics, method, assumptions, and limitations.
5. A planner acts on the recommendations (share, reuse, repair, reallocate, buy only what is missing), and the next data refresh shows the change in the same views. School-level records are the planned next data layer; the current build works on the published country panel.

## Model approach

- **Problem framing:** the model predicts the lower secondary completion rate (percent of the relevant age group) for a country-year, from education system indicators. The prediction feeds three transparent derived quantities in the dashboard: an efficiency score (outcome per unit of spending), a risk score (100 minus predicted completion), and rule-based reallocation recommendations tied to observed indicator values versus the SSA median. Recommendations are advisory; the planner keeps the final decision.
- **Features (14):** year, enrolment primary gross, enrolment secondary gross, out-of-school primary, out-of-school lower secondary, primary completion, primary pupil-teacher ratio, government education spending (% of GDP), government education spending (% of government expenditure), trained teachers primary, trained teachers secondary, adult literacy, youth literacy, GDP per capita (USD). Five features were dropped for missingness above 60 percent (both expenditure per student series, both net enrolment series, secondary pupil-teacher ratio) and the rest are median-imputed inside the pipeline. Headcount columns (pupils, population) are excluded as features because they measure country size, not system performance.
- **Model type:** RandomForestRegressor (300 trees, `random_state=42`), chosen by test R2 over a Ridge baseline and a GradientBoostingRegressor. Full code: `src/train_model.py`; derivation of scores and recommendations: `src/generate_outputs.py`.
- **Training and evaluation:** 120 model rows; the SSF aggregate (14 rows) is excluded from training and kept as a benchmark, leaving 106 rows from 12 countries. Random split with `random_state=42`: 84 train, 22 test (stratification is not possible on a continuous target). Measured results: train R2 0.9817, test R2 0.8960, test MAE 4.24 percentage points, test RMSE 6.50 percentage points, 5-fold cross-validated R2 0.8823 +- 0.0986 (train split). Out-of-time check, reported honestly next to the random-split figure: the same pipeline trained on years up to 2020 and tested on 2021 to 2024 scores test R2 0.786, test MAE 8.52, test RMSE 11.07 on 29 rows (see `model/time_split_metrics.json`). The 0.896 figure is the random-split test score, where rows from the same country in adjacent years sit on both sides of the split. Baselines: Ridge test R2 0.7344, GradientBoostingRegressor test R2 0.8925. Top features: secondary gross enrolment 46.6%, GDP per capita 30.2%, primary completion 8.8%. Full metrics: `model/metrics.json`; model card: `model/README.md`; reproducible analysis: `notebooks/02_model_development.ipynb`.
- **Limits:** Nigeria contributes one training row (2010) only, because its lower secondary completion was never reported after 2010, so any recent-year Nigeria prediction (36.26%, risk 63.74 High) is an out-of-sample extrapolation and is labelled as such. The test set has 22 rows, so test metrics carry wide uncertainty. Several series are stale (Ghana pupil-teacher ratios stop in 2019, Ghana expenditure per student stops in 2014) and are shown with their year. Impact figures for Nigeria and Ghana are scenario estimates from stated assumptions (see `app/data/model_outputs.json`), not measured outcomes.

## Dashboard

Live at https://dunoil.github.io/learnloop/ (GitHub Pages, free static hosting), and runnable locally by opening `app/index.html` or serving `app/` with any static server. The dashboard is a static HTML, CSS, and JavaScript app with no build step, no backend, and no paid service, so it works on low bandwidth and can be opened from a file.

Who uses it and what each view supports: a country, ministry, or NGO planner picks a country and sees, on one page, where that system stands and what to do next. The main views are: a country selector (Nigeria and Ghana first as focus countries, then the 10 comparators; the regional benchmark appears only in the comparison chart); 10 KPI cards (completion, enrolment, out-of-school, pupil-teacher ratios, spending, risk score and band, efficiency score); three hand-rolled SVG charts (countries ranked by lower secondary completion, latest estimate, completion versus government spending share, selected country versus the Sub-Saharan Africa benchmark); a recommendations panel (area, action, basis value versus the SSA median, expected effect); an impact panel (money, textbooks, learners, CO2, each labelled ESTIMATE); and a model panel (algorithm, features, train and test metrics, out-of-time check, method, assumptions, limitations). Every number on screen comes from `app/data/model_outputs.json`; missing indicators render as "No data" rather than a guessed value, and model predictions are labelled as estimates where they are extrapolations. Data loads over HTTP and falls back to an embedded copy for file access. Source and retrieval date (World Bank API, 28 Nov 2026) are shown in the footer.

## Impact method

Impact is measured as described in `IMPACT.md`. In short: we measure changes in resource use that can be traced to LearnLoop recommendations, using the formulas in `IMPACT.md`. We report evidence and estimates separately, and we state every assumption in plain language.

Headline impact figures (scenario estimates, not measured outcomes, from `app/data/model_outputs.json`, method and assumptions in `IMPACT.md`): if reallocation through reuse, sharing, and repair avoids 10% of learning materials spending, Nigeria saves an estimated USD 15,551,036, 3,110,207 textbooks not reprinted, 3,110,207 learners reached, and 7,775,518 kg of CO2 avoided; Ghana saves an estimated USD 21,507,756, 4,301,551 textbooks, 4,301,551 learners, and 10,753,878 kg of CO2 avoided. Combined, the two focus countries save an estimated USD 37,058,792 and 7,411,758 textbooks. These figures are estimates under stated assumptions (10% of education spending on learning materials, 10% of that avoidable, USD 5.00 per textbook, one learner per reused textbook, 2.5 kg CO2 per textbook not printed). Change any assumption and the estimate changes with it. No impact figure is claimed for the other countries: impact is estimated only for the two focus countries.

## Scalability

- A new country joins by adding its World Bank WDI rows to the panel in `data/processed/`; no new system or hardware purchase is needed, and the dashboard is a static site. School-level onboarding, where each school records what it has (resources by type, subject, class, location, condition, use), is the next data layer.
- The same approach extends from Nigeria and Ghana to the other countries in the panel, because the model already covers 12 countries plus the regional benchmark on one shared schema, and the dashboard already renders any country in `model_outputs.json`.
- What stays free: the dashboard is a static site on GitHub Pages, the model runs on open tooling (Python, pandas, scikit-learn), the data comes from the free World Bank API, and no paid service is required to run the core product.
- What would need to change for a larger deployment, stated honestly: school-level records would replace the country panel as the modelling grain, which needs a data collection partnership with schools and districts; the Nigeria prediction needs fresh completion data, because the current value is an extrapolation from a single 2010 row; and a pilot with real schools is needed before any impact figure can be called measured rather than estimated.
- **Who funds the books, by level (Nigeria):** researched by Metro Smash, 28 Nov 2026 (GitHub Issue #3, citing the TETFund Intervention Guidelines 2023 and the TETFund Act 2011). TETFund is a Federal Government intervention agency, not an NGO, and its Library Development Intervention covers public tertiary institutions only (federal and state universities, polytechnics, and Colleges of Education). Primary and secondary schools cannot apply to TETFund directly. For basic education the public funding route is UBEC through SUBEBs and LGEAs, and for senior secondary it is the State Ministry of Education and state agencies, with NGOs, CSR programmes, alumni, and PTAs as additional channels. The old Education Trust Fund (1993) covered all levels; the TETFund Act 2011 refocused the fund on tertiary education, so older ETF references must not be read as evidence that primary or secondary schools can apply today. When the school-level layer is built, its ranking view must be routed to the funder that matches the school's level.

## Roadmap

Nothing in this section is built yet. It is the plan for what comes after the hackathon, in the order the work must happen, because each phase depends on the one before it. The submitted build is the country-level dashboard described above; the roadmap does not change what is submitted.

### Phase 1: Data Foundation

School registration, per-school inventory records (books by subject; condition: good, damaged, lost; computers, tablets, desks, chairs; unused items; loan and transfer history), enrolment counts, and an inventory dashboard. This phase gates everything after it: without real school records, no allocation, forecasting, or impact feature can run on real data. The ranking page shipped with this submission (`app/ranking.html`, 30 fictional Nigerian institutions, clearly labelled demo data) is the prototype of the Phase 2 allocation idea, not a substitute for this phase.

### Phase 2: Intelligent Optimization

Demand forecasting (books, devices, enrolment growth, stock shortages, budget needs for next year); a resource allocation engine that finds surplus schools and shortage schools, matches donors to recipients, computes quantities to move, weighs distance and transport cost, and prioritises the highest-need schools; school mapping on OpenStreetMap (locations, distribution of books and devices, shortage visualisation, efficient distribution routes); logistics optimisation with linear programming (OR-Tools). The model must be retrained on real school data once it exists; the current country-level model is the starting point, not the final engine.

Target behaviour, as a worked example: a planner asks where 5,000 unused maths books across 10 schools should go, and LearnLoop answers with the surplus schools, the shortage schools, the quantities to move, the distribution cost, the priority order, and the estimated saving. If inventory data is missing, the system says so instead of inventing figures.

### Phase 3: Operational Platform

User accounts with role-based access control; a school administrator portal; a government portal; a donor and NGO portal where organisations see schools in need, choose a need type, track aid, and receive delivery proof and impact reports, with transparent use of funds; and an approval workflow. A backend API and a PostgreSQL database arrive in this phase; the submitted build is deliberately a static site with no backend, so it runs on low bandwidth with no paid service.

### Phase 4: AI Intelligence

An AI education assistant that answers planner questions from the data, with controlled data access and a hard rule against inventing figures when inventory data is missing; anomaly detection that flags suspicious inventory reports (self-reported figures can be incomplete, outdated, inflated, or simply wrong) for independent verification before any funding decision; budget optimisation that compares scenarios and explains which option saves most and why; scenario simulation.

### Phase 5: Impact and Expansion

Real impact tracking: books actually redistributed, learners actually reached, money actually saved, devices actually repaired, waste reduced, and CO2 avoided, with measured results, estimates, and projections reported separately and never mixed. Then a pilot with real schools, a performance evaluation, and expansion to other countries.

### If resources are limited: the top three

1. **School inventory database (Phase 1).** Without real records of what exists, the AI cannot know what to distribute.
2. **AI resource allocation engine (Phase 2).** This is what turns LearnLoop from an analytics dashboard into a tool that moves resources.
3. **Real-time impact tracking (Phase 5).** This is what proves whether the recommendations actually save money and help students.

### Technical notes for the roadmap

Model selection for future runs should use cross-validation rather than test R2 alone (the submitted run selected by test R2; its 5-fold cross-validated R2 is 0.8823). Temporal and cross-country validation must be repeated on school-level data. Fresh Nigeria completion data is needed before any Nigeria prediction is used as a basis for distribution decisions, because the current Nigeria prediction is an extrapolation from a single 2010 row. Logging and an audit trail arrive with the backend in Phase 3.

## Risks and limits

- **Data quality:** published figures may be incomplete or out of date. LearnLoop must show data gaps clearly rather than hide them behind a confident output.
- **Data availability:** published figures for the region may be sparse or dated. Where no reliable figure exists, we say so instead of inventing one.
- **Model limits:** a model trained on limited data will make mistakes. Recommendations are advisory, and the planner keeps the final decision.
- **Adoption:** a dashboard only helps if staff use it. The design must stay simple enough to use with limited time and limited connectivity.
- **Scope:** LearnLoop optimises the resources a school system already has. It does not fix funding gaps, and it does not replace the need for investment in schools.

## Team

Team 343, 10Alytics Global Hackathon 2026.

- Novia Idawati (team lead): overall software build, integration, schedule, submission.
- Metro Smash (Ajiboye Toluwalase): model, data, and technical build.
- Anthony Ngmen-Maalo Dabortah: visuals, UI, and presentation deck.
