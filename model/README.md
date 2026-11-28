# model

Trained LearnLoop model artifacts, evaluation report, and model card.

## Model card

- **Model:** LearnLoop completion model, `RandomForestRegressor` (300 trees, `random_state=42`), with median imputation inside the pipeline.
- **Target:** lower secondary completion rate, percent (`target_completion_lower_secondary`).
- **Training data:** `data/model_dataset.csv`, 120 country-year rows. The Sub-Saharan Africa aggregate (SSF, 14 rows) is excluded from training and kept as a benchmark only, leaving 106 rows from 12 countries. Split at random (`random_state=42`): 84 train, 22 test. Stratification is not possible on a continuous target.
- **Features (14):** year, enrolment primary gross, enrolment secondary gross, out-of-school primary, out-of-school lower secondary, primary completion, primary pupil-teacher ratio, government education spending (% of GDP), government education spending (% of government expenditure), trained teachers primary, trained teachers secondary, adult literacy, youth literacy, GDP per capita (USD).
- **Dropped (over 60 percent missing):** expenditure per student secondary (77.5%), secondary net enrolment (75.0%), primary net enrolment (65.0%), secondary pupil-teacher ratio (63.3%), expenditure per student primary (62.5%). Remaining features are median-imputed inside the pipeline, fitted on the training split only.
- **Headcounts excluded as features:** primary pupils, secondary pupils, population ages 0 to 14, population total (country size, not system performance).

## Measured metrics (from a real run of `src/train_model.py`)

| Model | Train R2 | Test R2 | Test MAE | Test RMSE | CV R2 (5-fold, train) |
|---|---|---|---|---|---|
| Ridge (baseline) | 0.8466 | 0.7344 | 7.11 | 10.39 | 0.6963 +- 0.1709 |
| RandomForestRegressor (chosen) | 0.9817 | 0.8960 | 4.24 | 6.50 | 0.8823 +- 0.0986 |
| GradientBoostingRegressor | 0.9995 | 0.8925 | 4.44 | 6.61 | 0.8955 +- 0.0797 |

Winner picked by test R2: RandomForestRegressor. Test MAE and RMSE are in percentage points of completion rate. The test set has 22 rows, so test metrics carry wide uncertainty.

Top features by importance: secondary gross enrolment 46.6%, GDP per capita 30.2%, primary completion 8.8%, primary gross enrolment 4.0%, government education spending (% of GDP) 2.4%. Full ranking: `model/feature_importance.csv`.

## Derived quantities

- **efficiency_score (0 to 100):** 100 times (ln(predicted completion / gov education spending % of GDP) minus ln(min ratio)) divided by (ln(max ratio) minus ln(min ratio)), ratios over the 12 countries. Measures outcome per unit of spending, not outcome level. Nigeria scores 100.0 because its reported spending is 0.32% of GDP (2023); read it with the risk score, never alone.
- **risk_score (0 to 100):** 100 minus predicted completion. Bands: High 55 or above, Medium 35 to below 55, Low below 35.
- **Recommendations:** rule based, each fired when a country's latest indicator value sits on the weak side of the SSA median of latest values across the 12 countries. Each states the area, action, basis value, and expected effect in words.

## Nigeria caveat (read first)

Nigeria contributes one training row (2010) only, because its lower secondary completion was never reported after 2010. Its recent-year prediction (36.26% completion, risk 63.74 High) is an out-of-sample extrapolation from other countries, labelled as such in `app/data/model_outputs.json`, and must not be presented as a measured value. Ghana's latest prediction (85.11%, risk 14.89 Low) is a measured 2024 value.

## Impact estimates (Nigeria and Ghana only)

Scenario estimates, not measured results. Method and assumptions are stated in `src/generate_outputs.py` and in `app/data/model_outputs.json`. Nigeria: about USD 15,551,036 saved, 3,110,207 textbooks saved, 3,110,207 learners reached, 7,775,518 kg CO2 avoided. Ghana: about USD 21,507,756 saved, 4,301,551 textbooks saved, 4,301,551 learners reached, 10,753,878 kg CO2 avoided.

## Files

- `learnloop_model.joblib`: the winning pipeline (imputer plus RandomForestRegressor).
- `metrics.json`: metrics for all three models, feature list, and row counts.
- `feature_importance.csv`: feature importances of the winning model.

## Reproduce

From the repository root:

```bash
PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages python3 src/train_model.py
PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages python3 src/generate_outputs.py
```

Dependencies: see `requirements.txt`. The `PYTHONPATH` prefix is needed on this VM because `pip install --user` lands in `~/.local/lib/python3.12/site-packages`, which is not on the default `sys.path`.
