# LearnLoop: Proposal

**Team 343 | 10Alytics Global Hackathon 2026 | Track: Education | SDG 12: Responsible Consumption and Production**

## Problem

Schools in Sub-Saharan Africa, with a focus on Nigeria and Ghana, face a persistent mismatch between learning resources and learning needs. Textbooks, devices, and printed materials are limited, and they are not always where they are needed most. Some classrooms hold resources that sit unused, while others go without. School leaders often lack a shared, up to date view of what exists, what is being used, and what is missing, so purchasing, sharing, and reuse decisions are made without evidence.

The problem is not only scarcity. It is also waste and misallocation: buying duplicates of what is already available, letting usable materials sit idle, and replacing items that could be repaired or shared. For schools with tight budgets, each wasted purchase is learning time lost for students.

## Evidence

All figures cited in this proposal come from `data/SOURCES.md`, which lists each source, its origin, its licence, and the date it was accessed.

TODO: Add the evidence figures here once the data track has collected and verified them. Each figure must cite its source file and the exact value in `data/SOURCES.md`. No figure is stated here until it is verified.

Planned evidence to collect:

- Resource availability and shortage in schools in Nigeria and Ghana.
- Textbook and device sharing, reuse, and loss rates where published data exists.
- Cost and budget pressure on school resource purchasing where published data exists.
- Any gaps in the published data, stated plainly where no reliable figure exists.

## Solution

LearnLoop is an AI learning resource optimizer. It gives a school a clear answer to three questions: what do we have, what do we need, and what should we do next.

The product has three parts:

1. **Data intake:** a simple way to record resources by type, subject, class, location, condition, and use.
2. **Model:** an analysis that estimates demand, flags surplus and shortage, and ranks reuse, sharing, repair, and purchase actions.
3. **Dashboard:** a plain language view for school leaders showing gaps, surplus, and recommended next steps.

LearnLoop does not ask schools to buy new systems or hardware. It works with the records they already keep, and it prioritises using what exists before recommending any purchase.

## How LearnLoop works

TODO: Fill in the end to end flow once the data, model, and dashboard tracks have agreed the data schema.

Planned flow:

1. A school records its resources and recent use.
2. The data is cleaned and standardised into the shared schema in `data/processed/`.
3. The model estimates demand per subject and class, and compares it with available stock.
4. The dashboard shows surplus, shortage, and recommended actions, with the underlying numbers visible for checking.
5. The school acts on the recommendations, updates the records, and the picture improves over time.

## Model approach

- **Problem framing:** the model predicts the lower secondary completion rate (percent of the relevant age group) for a country-year, from education system indicators. The prediction feeds three transparent derived quantities in the dashboard: an efficiency score (outcome per unit of spending), a risk score (100 minus predicted completion), and rule-based reallocation recommendations tied to observed indicator values versus the SSA median. Recommendations are advisory; school leaders keep the final decision.
- **Features (14):** year, enrolment primary gross, enrolment secondary gross, out-of-school primary, out-of-school lower secondary, primary completion, primary pupil-teacher ratio, government education spending (% of GDP), government education spending (% of government expenditure), trained teachers primary, trained teachers secondary, adult literacy, youth literacy, GDP per capita (USD). Five features were dropped for missingness above 60 percent (both expenditure per student series, both net enrolment series, secondary pupil-teacher ratio) and the rest are median-imputed inside the pipeline. Headcount columns (pupils, population) are excluded as features because they measure country size, not system performance.
- **Model type:** RandomForestRegressor (300 trees, `random_state=42`), chosen by test R2 over a Ridge baseline and a GradientBoostingRegressor. Full code: `src/train_model.py`; derivation of scores and recommendations: `src/generate_outputs.py`.
- **Training and evaluation:** 120 model rows; the SSF aggregate (14 rows) is excluded from training and kept as a benchmark, leaving 106 rows from 12 countries. Random split with `random_state=42`: 84 train, 22 test (stratification is not possible on a continuous target). Measured results: train R2 0.9817, test R2 0.8960, test MAE 4.24 percentage points, test RMSE 6.50 percentage points, 5-fold cross-validated R2 0.8823 +- 0.0986 (train split). Baselines: Ridge test R2 0.7344, GradientBoostingRegressor test R2 0.8925. Top features: secondary gross enrolment 46.6%, GDP per capita 30.2%, primary completion 8.8%. Full metrics: `model/metrics.json`; model card: `model/README.md`; reproducible analysis: `notebooks/02_model_development.ipynb`.
- **Limits:** Nigeria contributes one training row (2010) only, because its lower secondary completion was never reported after 2010, so any recent-year Nigeria prediction (36.26%, risk 63.74 High) is an out-of-sample extrapolation and is labelled as such. The test set has 22 rows, so test metrics carry wide uncertainty. Several series are stale (Ghana pupil-teacher ratios stop in 2019, Ghana expenditure per student stops in 2014) and are shown with their year. Impact figures for Nigeria and Ghana are scenario estimates from stated assumptions (see `app/data/model_outputs.json`), not measured outcomes.

## Dashboard

TODO: Fill in once the dashboard track has built the first version.

Planned content for this section:

- Who uses the dashboard, and what decision each view supports.
- The main views: overview, surplus and shortage, recommendations, and school level detail.
- How the dashboard loads data from `app/data/`, and how often that data is refreshed.
- Accessibility and low bandwidth notes, including that the dashboard must work as a static site with no paid service.

## Impact method

Impact is measured as described in `IMPACT.md`. In short: we measure changes in resource use that can be traced to LearnLoop recommendations, using the formulas in `IMPACT.md` once the model exists. We report evidence and estimates separately, and we state every assumption in plain language.

TODO: Add the headline impact figures here once they are calculated from real model outputs using the method in `IMPACT.md`. No impact figure is stated until it is calculated.

## Scalability

TODO: Fill in once the data schema and dashboard are built.

Planned points:

- How a new school onboards, and what data it needs to start.
- How the same approach extends from one school to a district, and from Nigeria and Ghana to other countries in Sub-Saharan Africa.
- What stays free: the dashboard is a static site, the model runs on open tooling, and no paid service is required to run the core product.
- What would need to change for a larger deployment, stated honestly.

## Risks and limits

- **Data quality:** school records may be incomplete or out of date. LearnLoop must show data gaps clearly rather than hide them behind a confident output.
- **Data availability:** published figures for the region may be sparse or dated. Where no reliable figure exists, we say so instead of inventing one.
- **Model limits:** a model trained on limited data will make mistakes. Recommendations are advisory, and school leaders keep the final decision.
- **Adoption:** a dashboard only helps if staff use it. The design must stay simple enough to use with limited time and limited connectivity.
- **Scope:** LearnLoop optimises the resources a school already has. It does not fix funding gaps, and it does not replace the need for investment in schools.

## Team

Team 343, 10Alytics Global Hackathon 2026.

TODO: Add team member names, roles, and responsibilities once confirmed.
