# LearnLoop: Impact

**Team 343 | 10Alytics Global Hackathon 2026 | Track: Education | SDG 12: Responsible Consumption and Production**

## What we measure

LearnLoop measures whether schools use their learning resources better after following its recommendations. We focus on outcomes that can be observed in school records, not on claims that cannot be checked. In this build, impact is estimated from published country data under a stated scenario (see Method). Nothing in this file is presented as a measured outcome from a real pilot, because no pilot has run yet.

The four headline measures:

- **Money saved:** education spending avoided by reusing, sharing, and repairing learning materials instead of buying new ones, in USD.
- **Textbooks saved:** textbooks not reprinted because an existing copy was reused or shared.
- **Learners reached:** additional learners who get a needed textbook because a reused copy reaches them, counted as one learner per reused textbook.
- **CO2 avoided:** emissions avoided by not reprinting textbooks, in kg CO2e.

## Method

Scenario: reallocation through reuse, sharing, and repair avoids 10% of learning materials spending. All inputs come from the World Bank World Development Indicators panel in `data/model_dataset.csv`, retrieved 28 Nov 2026. The calculation is done in `src/generate_outputs.py` and the results are stored in `app/data/model_outputs.json`.

Formulas, applied per focus country, using a single year for all inputs:

1. Education spending = government education spending (% of GDP) x GDP per capita (USD) x total population.
2. Materials spending = education spending x 10% (assumption A1).
3. Money saved = materials spending x 10% (assumption A2, the avoidable share).
4. Textbooks saved = money saved / USD 5.00 (assumption A3, unit cost per textbook).
5. Learners reached = textbooks saved x 1 (assumption A4, one learner per reused textbook).
6. CO2 avoided = textbooks saved x 2.5 kg CO2e (assumption A5, per textbook not printed).

Inputs used (all from the World Bank panel):

| Input | Nigeria | Ghana |
|---|---|---|
| Year used for all inputs | 2023 | 2022 |
| Government education spending, % of GDP | 0.32% | 2.91% |
| GDP per capita, USD | 2,138.76 | 2,229.89 |
| Total population | 227,882,945 | 33,149,152 |
| Education spending (calculated) | about USD 1,555,103,628 | about USD 2,150,775,641 |

Note on Nigeria GDP per capita: the 2024 value (USD 1,084.16) is a sharp fall from 2023 (USD 2,138.76) and is treated as an outlier year, so the 2023 value is used for the Nigeria calculation. Ghana uses 2022 because that is the latest year with government education spending reported.

## Results (estimates)

| Measure (estimate) | Nigeria | Ghana | Combined |
|---|---|---|---|
| Money saved, USD | 15,551,036.28 | 21,507,756.41 | 37,058,792.69 |
| Textbooks saved | 3,110,207 | 4,301,551 | 7,411,758 |
| Learners reached | 3,110,207 | 4,301,551 | 7,411,758 |
| CO2 avoided, kg | 7,775,518.14 | 10,753,878.20 | 18,529,396.34 |

These are scenario estimates under the assumptions below, not measured results. Change any assumption and the estimate changes with it. No impact figure is reported for the other countries in the panel: impact is estimated only for the two focus countries, Nigeria and Ghana.

## Assumptions (explicit)

- A1: 10% of education spending goes to learning materials (textbooks, printed materials, devices). This is an assumption, not a published figure; no reliable materials share is published for these countries in the panel.
- A2: 10% of that materials spending is avoidable through reuse, sharing, and repair. This is the scenario definition, not a measured rate.
- A3: USD 5.00 per textbook. A round planning figure, not a quoted price.
- A4: one additional learner reached per reused textbook. A one to one planning assumption.
- A5: 2.5 kg CO2e avoided per reprinted textbook not printed. A planning factor for paper, printing, and distribution of a typical school textbook.
- A6: a single year of inputs per country (2023 for Nigeria, 2022 for Ghana), chosen as the latest year with government education spending reported. The Nigeria 2024 GDP per capita outlier is not used.
- A7: the model prediction for Nigeria (36.26% completion) is an out-of-sample extrapolation and does not enter the impact calculation; impact uses only reported spending, GDP per capita, and population.

## What is evidence vs estimate

We keep evidence and estimates separate, because mixing them makes the impact claim impossible to check.

- **Evidence:** a value taken directly from a published dataset or a measured model run. It cites its source and can be rechecked. In this build, the evidence is: the World Bank indicator values in `data/DATA-SUMMARY.md` (with years), the model metrics in `model/metrics.json` (test R2 0.8960, test MAE 4.24, test RMSE 6.50), and the recommendation rules in `src/generate_outputs.py`.
- **Estimate:** a value calculated from evidence using a stated formula and stated assumptions. It cites the formula, the inputs, and the assumptions, and it is labelled as an estimate. In this build, the estimates are: the four headline measures above, and the model predictions for countries with no measured completion value (including Nigeria 36.26%).
- **Not reported:** a value with no source, no formula, and no assumption. We do not report it. That is why no impact figure appears for the ten non-focus countries, and why no school-level impact is claimed.

## What would make this measured, not estimated

A pilot with real schools: record baseline resource use (what exists, what is used, what is missing) in school records, apply the LearnLoop recommendations, then re-measure the same measures after the actions, using the same definitions. The measured change, with baseline value, after value, and difference per measure, would replace the scenario estimates above. Until then, the figures in this file stay labelled as estimates.

## Limitations

- The scenario assumes a fixed avoidable share (10%) with no pilot evidence for that rate in these countries.
- Country-level spending is a coarse proxy for school-level materials spending; the materials share (A1) is the most uncertain input.
- Nigeria's completion prediction is an extrapolation from one 2010 training row and is not used in the impact calculation, but it does drive the risk score and recommendations shown in the dashboard.
- The test set for the model has 22 rows, so the model metrics carry wide uncertainty, and several input series are stale (see `data/DATA-SUMMARY.md`).
