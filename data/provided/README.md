# Organizer-provided Education Track dataset

Files in this folder are verbatim copies of the dataset the organizers
linked from the dashboard Case Study sub-tab ("Suggested Data Starting
Points", Datasets link), retrieved 29 Nov 2026:

- Source folder: "Education Track" on Google Drive,
  https://drive.google.com/drive/folders/1L3UlhsBPt0o7faUrB1yECs5oJ4mCO9LE
- Retrieved: 29 Nov 2026. Files are stored untouched, exactly as
  downloaded. No value was edited, filled, or interpolated.

## Files

| File | Rows | Years | Contents |
|---|---|---|---|
| basic_edu_share.csv | 468 | 1820-2020 | Share of population with no formal education, and with some formal education |
| gender_edu_gap.csv | 9,228 | 1820-2021 | Gross enrolment ratio, tertiary, female and male; total net enrolment rate, primary and secondary, female and male |
| learning_adjusted_years.csv | 637 | 2010-2020 | Learning-Adjusted Years of School |
| out_of_school_children.csv | 2,580 | 1970-2019 | Out-of-school children, adolescents and youth of primary and secondary school age, male and female (number) |

All four files use the Our World in Data format (Entity, Code, Year),
and the indicator names match UNESCO Institute for Statistics series.

## Cross-check against LearnLoop, 29 Nov 2026

The provided files were checked against the LearnLoop World Bank WDI
panel (`data/SOURCES.md`). Findings:

1. **No completion-rate series.** None of the four files carries a
   completion rate, so the provided dataset cannot train or validate
   the LearnLoop completion model (target SE.SEC.CMPT.LO.ZS). The WDI
   panel remains the training data, and no model input, prediction, or
   impact figure in this repository comes from these files.
2. **Learning-Adjusted Years of School corroborate the gap.**
   Nigeria: 4.25 years (2017), 5.04 (2018 and 2020). Ghana: 5.70
   (2017), 5.83 (2018), 5.96 (2020). Ghana is ahead by about 0.9
   years, the same direction as the completion gap (Ghana 85.11%
   measured lower secondary completion in 2024; Nigeria 44.23%
   measured in 2010, 36.26% predicted).
3. **A real gender gap in Nigeria.** Primary net enrolment, female,
   runs 57-63% against male 70-78% across the 2000s; tertiary gross
   enrolment in 2018 is 10.13% female against 14.01% male. This
   supports the equity case in the proposal; it is not a model input.
4. **Nigeria is missing again.** `out_of_school_children.csv` has
   zero Nigeria rows (Ghana has 13 rows, 1999-2019). This is one more
   Nigeria data gap, consistent with the gaps already stated in
   `PROPOSAL.md`.
5. **Population shares are context only.** Share of population with
   no formal education: Nigeria 28% (2015) to 23% (2020); Ghana 33%
   (2015) to 29% (2020). These cover the whole population, not
   school-age completion, so they are not comparable to completion
   rates and are cited here as context only.

Conclusion: the organizer-provided files corroborate the direction of
LearnLoop's findings and add learning-quality and gender context, but
they do not change any figure in the model, the dashboard, the deck,
or the impact estimates. The dashboard labels them "Suggested Data
Starting Points"; the kickoff slides say teams find their own data.
LearnLoop's training data is the documented WDI panel, and these
files are kept here so a reviewer can verify the cross-check.
