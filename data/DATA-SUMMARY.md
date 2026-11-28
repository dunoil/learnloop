# Data Summary: LearnLoop Education Indicators

Team 343, 10Alytics Global Hackathon 2026. Product: LearnLoop, an AI learning resource optimizer for schools in Sub-Saharan Africa (focus Nigeria and Ghana), Track Education under SDG 12 Responsible Consumption and Production.

Source: World Bank API v2 (World Development Indicators, education series compiled from UNESCO Institute for Statistics data). Retrieval date: 28 Nov 2026. Full source table: data/SOURCES.md. Raw responses: data/raw/.

Coverage: 13 countries (NGA, GHA, SSF Sub-Saharan Africa aggregate, KEN, ETH, SEN, CIV, TZA, UGA, RWA, ZAF, BEN, TGO), years 2010 to 2024, 23 indicators with data. Long panel: 4,485 rows. Wide panel: 195 rows (13 countries x 15 years).

## Latest available values: Nigeria, Ghana, Sub-Saharan Africa

Each value is the latest non-null value in 2010-2024, with its year. "No data" means the World Bank API returned null for every year 2010-2024 for that country and indicator. Values are reproduced exactly as returned; nothing was estimated or filled.

### Enrollment (% gross)

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Primary enrollment, gross | 89.59% (2023) | 100.97% (2024) | 97.10% (2024) |
| Secondary enrollment, gross | 46.89% (2023) | 75.72% (2024) | 45.91% (2024) |
| Primary enrollment, net | 64.14% (2010) | 86.16% (2019) | No data |
| Secondary enrollment, net | No data | 57.24% (2019) | 35.58% (2018) |

### Out of school (% of relevant age group)

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Children out of school, primary | 24.32% (2023) | 4.77% (2024) | No data |
| Adolescents out of school, lower secondary | No data | 5.17% (2024) | No data |

### Completion (% of relevant age group)

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Primary completion | 70.16% (2010) | 97.50% (2024) | 68.91% (2024) |
| Lower secondary completion (model target) | 44.23% (2010) | 85.11% (2024) | 44.36% (2023) |

### Pupil-teacher ratio

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Primary | 37.55 (2010) | 26.99 (2019) | 37.36 (2018) |
| Secondary | 23.20 (2010) | 15.17 (2019) | 21.61 (2018) |

### Expenditure

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Government expenditure on education, % of GDP | 0.32% (2023) | 2.91% (2022) | 3.26% (2023) |
| Government expenditure on education, % of government expenditure | 2.98% (2024) | 13.18% (2022) | 15.38% (2024) |
| Expenditure per student, primary (% of GDP per capita) | No data | 6.44% (2014) | 11.14% (2012) |
| Expenditure per student, secondary (% of GDP per capita) | No data | 19.96% (2014) | No data |

### Teachers and literacy

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Trained teachers, primary (% of total) | 62.18% (2018) | 89.33% (2024) | 68.82% (2022) |
| Trained teachers, secondary (% of total) | 66.79% (2018) | 82.91% (2024) | 59.53% (2021) |
| Adult literacy rate (ages 15+) | 70.41% (2024) | 76.49% (2021) | 68.69% (2024) |
| Youth literacy rate (ages 15-24) | 81.36% (2024) | 91.51% (2021) | 78.98% (2024) |

### Scale and context

| Indicator | Nigeria | Ghana | Sub-Saharan Africa |
|---|---|---|---|
| Primary pupils enrolled | 33,415,352 (2023) | 4,984,126 (2024) | 196,802,048 (2024) |
| Secondary pupils enrolled | 15,198,844 (2023) | 3,334,409 (2024) | 81,429,824 (2024) |
| Population ages 0-14 | 95,430,802 (2024) | 12,331,256 (2024) | 525,168,102 (2024) |
| Population, total | 232,679,478 (2024) | 34,427,414 (2024) | 1,289,936,286 (2024) |
| GDP per capita (current US$) | 1,084.16 (2024) | 2,419.25 (2024) | 1,542.66 (2024) |

## Flags: surprising or missing values, stated honestly

1. Nigeria completion data stops in 2010. Both primary completion (70.16%) and lower secondary completion (44.23%) for Nigeria have their latest, and only, non-null value in 2010. Nigeria has no reported lower secondary completion value after 2010 in this dataset. This is the single most important data limitation for LearnLoop: the focus country has almost no recent target data.
2. Nigeria government spending on education is very low and falling. Government expenditure on education was 0.32% of GDP in 2023 (down from 0.55% in 2012) and 2.98% of government expenditure in 2024 (down from 9.26% in 2015). These are the values as returned by the World Bank API, verified against the raw JSON; the series is consistent year to year, so this is a real reported pattern, not a typo.
3. Nigeria GDP per capita fell sharply in 2024 to US$1,084.16, from US$2,138.76 in 2023 and US$2,899.16 in 2022, as returned by the API. This is consistent with the naira devaluation, but the model agent should treat 2024 as an outlier year for any GDP linked feature.
4. Nigeria secondary net enrollment has no data at all in 2010-2024, and neither do Nigeria expenditure per student (primary and secondary) and Nigeria adolescents out of school (lower secondary). Ghana secondary net enrollment is also stale, latest 2019.
5. Sub-Saharan Africa aggregate has no primary net enrollment and no primary out of school rate at all in 2010-2024, and its pupil-teacher ratios stop in 2018. Aggregate rows should not be treated as a 13th country in modeling without care; see the model dataset note below.
6. Ghana looks strong on the latest readings but several series are stale. Ghana lower secondary completion 85.11% (2024) and primary completion 97.50% (2024) are current, but its pupil-teacher ratios stop in 2019 and its expenditure per student figures stop in 2014. Do not present 2014 spending as current.
7. Net enrollment is thin everywhere. Across all 13 countries and 15 years, primary net enrollment has only 56 non-null values out of 195 country-years, and secondary net enrollment only 34. Gross enrollment is far better covered (165 and 119). Prefer gross enrollment as a model feature; treat net enrollment as a sparse secondary feature.

## Model dataset (data/model_dataset.csv)

Contract for the model agent. Columns: iso3, country, year, 22 numeric feature columns, plus target_completion_lower_secondary (lower secondary completion rate, %). Column names are lowercase with underscores and are stable; do not rename them.

Rows: 120 country-years with a non-missing target, out of 195 possible country-years. Rows where the target is missing were dropped; no target value was imputed.

Rows surviving by country (years in brackets): BEN 8 (2011, 2013-2016, 2020-2022); CIV 12 (2011, 2012, 2014-2020, 2022-2024); ETH 6 (2010, 2012, 2014, 2015, 2022, 2023); GHA 9 (2011-2015, 2017-2019, 2024); KEN 8 (2014-2016, 2019-2023); NGA 1 (2010 only); RWA 11 (2012, 2014-2019, 2021-2024); SEN 12 (2010-2015, 2019-2024); SSF 14 (2010-2023); TGO 14 (2010, 2011, 2013-2024); TZA 11 (2011-2013, 2016-2021, 2023, 2024); UGA 7 (2010-2014, 2016, 2017); ZAF 7 (2016, 2018-2023).

Warning for the model agent: Nigeria contributes only 1 training row (2010), so the model cannot learn Nigeria specific patterns from this panel and any Nigeria prediction for recent years is an out-of-sample extrapolation from other countries. The SSF aggregate contributes 14 rows; consider excluding it from training or treating it as a benchmark only, since it is an average of the same region, not an independent country. Features with high missingness (net enrollment, expenditure per student, literacy, secondary pupil-teacher ratio) will need imputation or dropping at modeling time; the missingness below is for the 120 model rows.

Missingness per column in model_dataset.csv (missing count out of 120 rows):

- iso3, country, year, population_ages_0_14, population_total, gdp_per_capita_usd, target_completion_lower_secondary: 0 missing (0.0%)
- enroll_primary_gross: 1 (0.8%); pupils_primary: 1 (0.8%)
- gov_exp_education_pct_gov_exp: 4 (3.3%); gov_exp_education_pct_gdp: 5 (4.2%)
- completion_primary_pct: 7 (5.8%)
- enroll_secondary_gross: 30 (25.0%); pupils_secondary: 30 (25.0%)
- trained_teachers_primary_pct: 34 (28.3%)
- out_of_school_primary_pct: 37 (30.8%)
- out_of_school_lower_secondary_pct: 51 (42.5%)
- pupil_teacher_primary: 56 (46.7%)
- trained_teachers_secondary_pct: 62 (51.7%)
- literacy_youth_pct: 67 (55.8%)
- literacy_adult_pct: 72 (60.0%)
- exp_per_student_primary_pct_gdp_pc: 75 (62.5%)
- pupil_teacher_secondary: 76 (63.3%)
- enroll_primary_net: 78 (65.0%)
- enroll_secondary_net: 90 (75.0%)
- exp_per_student_secondary_pct_gdp_pc: 93 (77.5%)

## Verification

Three values were spot-checked against the untouched raw JSON files and all matched exactly: Ghana lower secondary completion 2024, 85.1122970581055; Nigeria primary gross enrollment 2023, 89.5871124267578; Sub-Saharan Africa government expenditure on education (% of GDP) 2023, 3.25853222146531.

Row counts re-checked after writing: education_indicators_long.csv 4,485 data rows; education_indicators_wide.csv 195 data rows; model_dataset.csv 120 data rows. No file is empty. One indicator failed (SE.SEC.UNER.ZS, secondary out of school rate, archived by the World Bank); see SOURCES.md note 2. One direct UNESCO UIS API attempt returned HTTP 404; WDI is the source used.
