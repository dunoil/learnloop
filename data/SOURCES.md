# Sources

LearnLoop data track, Team 343, 10Alytics Global Hackathon 2026.

Retrieval date for every indicator below: 28 Nov 2026.
All indicators were fetched from the World Bank API v2 (https://api.worldbank.org/v2), no key required.
The World Bank World Development Indicators (WDI) education series are compiled from UNESCO Institute for Statistics (UIS) data, so WDI is the direct source used here. A direct UNESCO UIS SDMX API pull was attempted on 28 Nov 2026 and the tested dataflow URL returned HTTP 404, so no separate UIS file is included; the WDI values below already carry the UIS sourced education data.

Countries: NGA (Nigeria), GHA (Ghana), SSF (Sub-Saharan Africa aggregate), KEN (Kenya), ETH (Ethiopia), SEN (Senegal), CIV (Cote d'Ivoire), TZA (Tanzania), UGA (Uganda), RWA (Rwanda), ZAF (South Africa), BEN (Benin), TGO (Togo). Years: 2010 to 2024 (latest available per indicator).

Raw API responses are stored untouched in data/raw/, one JSON file per indicator plus a _metadata.json file per indicator with the indicator name and source as returned by the API.

## Indicator table

| Code | Full name | Source | API URL |
|---|---|---|---|
| SE.PRM.ENRR | School enrollment, primary (% gross) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.ENRR?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.ENRR | School enrollment, secondary (% gross) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.ENRR?format=json&date=2010:2024&per_page=20000 |
| SE.PRM.NENR | School enrollment, primary (% net) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.NENR?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.NENR | School enrollment, secondary (% net) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.NENR?format=json&date=2010:2024&per_page=20000 |
| SE.PRM.UNER.ZS | Children out of school (% of primary school age) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.UNER.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.UNER.LO.ZS | Adolescents out of school (% of lower secondary school age) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.UNER.LO.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.UNER.ZS | Children out of school, secondary (% of relevant age group) | WDI Database Archives | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.UNER.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.PRM.CMPT.ZS | Primary completion rate, total (% of relevant age group) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.CMPT.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.CMPT.LO.ZS | Lower secondary completion rate, total (% of relevant age group) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.CMPT.LO.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.PRM.ENRL.TC.ZS | Pupil-teacher ratio, primary | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.ENRL.TC.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.ENRL.TC.ZS | Pupil-teacher ratio, secondary | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.ENRL.TC.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.XPD.TOTL.GD.ZS | Government expenditure on education, total (% of GDP) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.XPD.TOTL.GD.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.XPD.TOTL.GB.ZS | Government expenditure on education, total (% of government expenditure) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.XPD.TOTL.GB.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.XPD.PRIM.PC.ZS | Government expenditure per student, primary (% of GDP per capita) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.XPD.PRIM.PC.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.XPD.SECO.PC.ZS | Government expenditure per student, secondary (% of GDP per capita) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.XPD.SECO.PC.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.PRM.TCAQ.ZS | Trained teachers in primary education (% of total teachers) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.TCAQ.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.TCAQ.ZS | Trained teachers in secondary education (% of total teachers) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.TCAQ.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.ADT.LITR.ZS | Literacy rate, adult total (% of people ages 15 and above) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.ADT.LITR.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.ADT.1524.LT.ZS | Literacy rate, youth total (% of people ages 15-24) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.ADT.1524.LT.ZS?format=json&date=2010:2024&per_page=20000 |
| SE.PRM.ENRL | Primary education, pupils | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.PRM.ENRL?format=json&date=2010:2024&per_page=20000 |
| SE.SEC.ENRL | Secondary education, pupils | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SE.SEC.ENRL?format=json&date=2010:2024&per_page=20000 |
| SP.POP.0014.TO | Population ages 0-14, total | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SP.POP.0014.TO?format=json&date=2010:2024&per_page=20000 |
| SP.POP.TOTL | Population, total | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/SP.POP.TOTL?format=json&date=2010:2024&per_page=20000 |
| NY.GDP.PCAP.CD | GDP per capita (current US$) | World Development Indicators | https://api.worldbank.org/v2/country/NGA;GHA;SSF;KEN;ETH;SEN;CIV;TZA;UGA;RWA;ZAF;BEN;TGO/indicator/NY.GDP.PCAP.CD?format=json&date=2010:2024&per_page=20000 |

## Notes, substitutions and failures

1. Lower secondary completion rate: the task brief suggested SE.LOW.CMPT.ZS, which the API rejects as an invalid code. The verified equivalent is SE.SEC.CMPT.LO.ZS, Lower secondary completion rate, total (% of relevant age group). This is the model target, column target_completion_lower_secondary. No data was invented; the substitution is a code correction only.

2. Out of school children, secondary (rate): the code SE.SEC.UNER.ZS exists in the indicator metadata catalogue (Children out of school, secondary, % of relevant age group, source listed as WDI Database Archives) but the data endpoint returns an error for it: The indicator was not found. It may have been deleted or archived. The raw error response is saved untouched as data/raw/SE.SEC.UNER.ZS.json. The column was therefore dropped from the wide and model files. Substitute used: SE.SEC.UNER.LO.ZS, Adolescents out of school (% of lower secondary school age), which is available and is kept as out_of_school_lower_secondary_pct.

3. Out of school children (number, headcount): no standalone World Bank indicator code exists for the headcount of out of school children at primary or secondary level (SE.PRM.OOSC, SE.SEC.OOSC and variants all return invalid value). Only the rates are published in WDI: SE.PRM.UNER.ZS for primary and SE.SEC.UNER.LO.ZS for lower secondary. No headcount was derived or estimated. A headcount can be approximated later only if the model agent documents the method, it is not in this dataset.

4. School-age population (headcount by school level): no standalone WDI indicator publishes the primary or secondary school-age population count (SP.POP.PRMN, SP.POP.SECN and similar codes are invalid). Substitutes included instead, clearly named: SP.POP.0014.TO, Population ages 0-14, total, as the school-age context population; SE.PRM.ENRL and SE.SEC.ENRL, primary and secondary pupils enrolled (headcounts); and SP.POP.TOTL, Population, total. No school-age headcount was derived.

5. Expenditure per student: available only as a share of GDP per capita, not in currency units: SE.XPD.PRIM.PC.ZS and SE.XPD.SECO.PC.ZS, Government expenditure per student, primary / secondary (% of GDP per capita). No currency conversion was applied.

6. SE.PRM.AGES (Primary school starting age, years) was probed and exists, but it is a constant structural descriptor, not a yearly outcome, so it was not added to the panel. It can be added on request.

7. All other requested indicators were fetched with the exact codes listed above and no other substitution was needed. Values are reproduced exactly as returned by the API, including nulls. Nulls are kept as empty cells in the CSVs, never filled or interpolated.

## Organizer-provided Education Track dataset (retrieved 29 Nov 2026)

The dashboard Case Study sub-tab links a "Suggested Data Starting
Points" Datasets folder ("Education Track" on Google Drive,
https://drive.google.com/drive/folders/1L3UlhsBPt0o7faUrB1yECs5oJ4mCO9LE).
The four CSVs were downloaded untouched on 29 Nov 2026 and are stored
in `data/provided/` with a cross-check note in `data/provided/README.md`.

- `basic_edu_share.csv`: 468 rows, 1820-2020, share of population with
  no formal education and with some formal education.
- `gender_edu_gap.csv`: 9,228 rows, 1820-2021, tertiary gross
  enrolment ratio and primary/secondary net enrolment rate, female
  and male.
- `learning_adjusted_years.csv`: 637 rows, 2010-2020,
  Learning-Adjusted Years of School.
- `out_of_school_children.csv`: 2,580 rows, 1970-2019, out-of-school
  children, adolescents and youth of primary and secondary school age,
  male and female (number).

Cross-check results: the provided files carry no completion-rate
series, so they cannot train or validate the model; the WDI panel
above remains the training data. They corroborate the findings:
Learning-Adjusted Years of School, Nigeria 4.25 (2017) to 5.04 (2018,
2020) against Ghana 5.70 (2017) to 5.96 (2020); a Nigeria gender gap
in primary net enrolment (female 57-63% vs male 70-78% in the 2000s)
and tertiary enrolment in 2018 (female 10.13% vs male 14.01%); and
zero Nigeria rows in the out-of-school headcount file, one more
Nigeria data gap. No model input, prediction, or impact figure in
this repository comes from these files.

## Files

- data/raw/*.json: untouched API responses, one per indicator, plus *_metadata.json per indicator.
- data/processed/education_indicators_long.csv: tidy long panel, 4,485 rows (23 indicators with data x 13 countries x 15 years).
- data/processed/education_indicators_wide.csv: wide panel, 195 rows (13 countries x 15 years), 23 indicator columns.
- data/model_dataset.csv: modeling panel, 120 rows, target target_completion_lower_secondary with no missing values. See DATA-SUMMARY.md for coverage and missingness.

