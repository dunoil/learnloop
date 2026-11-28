"""Generate app/data/model_outputs.json for the LearnLoop dashboard.

Team 343, 10Alytics Global Hackathon 2026. Product: LearnLoop, an AI learning
resource optimizer for country, ministry, and NGO planners in Sub-Saharan
Africa (focus Nigeria and Ghana), Track Education under SDG 12. The planner
picks a country and gets reallocation recommendations from the national
panel; school-level intake is the next step, not part of this build.

This script loads the trained model from model/learnloop_model.joblib and the
wide panel from data/processed/education_indicators_wide.csv, then builds the
dashboard contract file app/data/model_outputs.json. All numbers come from
those two sources plus data/model_dataset.csv metrics; nothing is invented.

Derived quantities (also defined in notebooks/02_model_development.ipynb)
------------------------------------------------------------------------
efficiency_score (0 to 100):
    ratio_c = predicted_completion_c / gov_exp_pct_gdp_c
    efficiency_score_c = 100 * (ln(ratio_c) - ln(ratio_min))
        / (ln(ratio_max) - ln(ratio_min))
    where ratio_min and ratio_max are the smallest and largest ratios among
    the 12 countries (the SSF aggregate is scored with the same bounds but
    does not set them). The log scale is used because education spending
    shows diminishing returns, so a raw ratio would let one very low spending
    value dominate the whole scale. The score measures outcome per unit of
    spending, not outcome level: a country can score high on efficiency while
    its completion rate is low, which signals underfunding, not success.
    Nigeria is the clearest case: its reported government education spending
    is 0.32 percent of GDP (2023), far below peers, so its ratio is the
    maximum and its efficiency score is 100. Read it together with the risk
    score, never alone.

risk_score (0 to 100):
    risk_score = 100 - predicted_completion, clipped to the range 0 to 100.
    Bands: High at 55 or above, Medium from 35 to below 55, Low below 35.
    A high risk score means a low predicted completion rate.

Recommendations:
    Rule based, one rule per indicator. A rule fires when a country's latest
    value sits on the weak side of the SSA median (the median of the latest
    values of the 12 countries, SSF excluded). Each recommendation states the
    area, the action, the basis value against the median, and the expected
    effect in words. If no rule fires, a sustain and share recommendation is
    added instead so every country has at least one action.

Predictions:
    For each country, the prediction uses a composite row built from the
    latest available value of each model feature (each feature keeps its own
    latest year), because no single recent year has all features reported.
    When a measured lower secondary completion rate exists for the latest
    year, predicted_completion reports that measured value and the note says
    "measured value". Otherwise predicted_completion is the model estimate.
    Nigeria has no measured completion after 2010, so its prediction is an
    out-of-sample extrapolation and is labelled as such.

Impact estimates (Nigeria and Ghana only, clearly labelled ESTIMATES):
    Scenario: a reallocation programme that avoids a share of learning
    materials spending through reuse, sharing, and repair.
    edu_spend_usd = gov_exp_pct_gdp / 100 * gdp_per_capita_usd * population,
        all three inputs taken from the same year (the latest year with a
        reported gov_exp_pct_gdp value).
    money_saved_usd = edu_spend_usd * 0.10 * 0.10
        (assumption: 10 percent of education spending goes to learning
        materials; assumption: 10 percent of that materials spending is
        avoidable through reuse, sharing, and repair).
    textbooks_saved = money_saved_usd / 5.00
        (assumption: USD 5.00 per textbook).
    learners_reached = textbooks_saved * 1
        (assumption: each reused textbook reaches one additional learner).
    co2_avoided_kg = textbooks_saved * 2.5
        (assumption: 2.5 kg CO2e avoided per reprinted textbook not printed).
    These are scenario estimates from stated assumptions, not measured
    results. No impact is estimated for other countries.

Run from the repository root (dependencies installed in your environment):
    python3 src/generate_outputs.py
"""

import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
WIDE_PATH = ROOT / "data" / "processed" / "education_indicators_wide.csv"
MODEL_PATH = ROOT / "model" / "learnloop_model.joblib"
METRICS_PATH = ROOT / "model" / "metrics.json"
OUTPUT_PATH = ROOT / "app" / "data" / "model_outputs.json"
GENERATED_DATE = "2026-11-28"

TARGET = "target_completion_lower_secondary"

FEATURES = [
    "year",
    "enroll_primary_gross",
    "enroll_secondary_gross",
    "out_of_school_primary_pct",
    "out_of_school_lower_secondary_pct",
    "completion_primary_pct",
    "pupil_teacher_primary",
    "gov_exp_education_pct_gdp",
    "gov_exp_education_pct_gov_exp",
    "trained_teachers_primary_pct",
    "trained_teachers_secondary_pct",
    "literacy_adult_pct",
    "literacy_youth_pct",
    "gdp_per_capita_usd",
]

# Contract key in model_outputs.json to wide panel column name.
INDICATORS = {
    "completion_primary": "completion_primary_pct",
    "enrollment_primary_gross": "enroll_primary_gross",
    "enrollment_secondary_gross": "enroll_secondary_gross",
    "out_of_school_primary": "out_of_school_primary_pct",
    "out_of_school_lower_secondary": "out_of_school_lower_secondary_pct",
    "pupil_teacher_primary": "pupil_teacher_primary",
    "pupil_teacher_secondary": "pupil_teacher_secondary",
    "gov_exp_pct_gdp": "gov_exp_education_pct_gdp",
    "gov_exp_pct_gov_exp": "gov_exp_education_pct_gov_exp",
    "trained_teachers_primary": "trained_teachers_primary_pct",
    "trained_teachers_secondary": "trained_teachers_secondary_pct",
    "literacy_youth": "literacy_youth_pct",
    "gdp_per_capita_usd": "gdp_per_capita_usd",
}

FOCUS = {"NGA", "GHA"}

# Impact scenario assumptions. Every one is stated in the output file, and
# the impact note repeats that the results are ESTIMATES.
MATERIALS_SHARE = 0.10
AVOIDABLE_SHARE = 0.10
TEXTBOOK_COST_USD = 5.00
LEARNERS_PER_TEXTBOOK = 1.0
CO2_KG_PER_TEXTBOOK = 2.5


def latest_value(frame):
    """Return (value, year) for the latest non-null value in a year sorted frame."""
    series = frame.dropna()
    if series.empty:
        return None, None
    row = series.iloc[-1]
    return float(row["value"]), int(row["year"])


def latest_by_column(group, column):
    """Latest non-null value of one column in a country group, with its year."""
    sub = group[["year", column]].rename(columns={column: "value"})
    sub = sub.sort_values("year")
    return latest_value(sub)


def risk_band(risk):
    if risk >= 55:
        return "High"
    if risk >= 35:
        return "Medium"
    return "Low"


def build_recommendations(values, medians, efficiency_score, is_ssf):
    """Rule based recommendations from latest values versus SSA medians.

    values: dict of indicator key to (value, year) or (None, None).
    medians: dict of indicator key to SSA median of latest values.
    Returns a list of recommendation dicts.
    """
    recs = []

    def basis_text(label, value, year, median):
        return (
            f"{label} {value:.2f} (latest {year}) vs SSA median {median:.2f}"
        )

    def add(area, action, basis, effect):
        recs.append(
            {
                "area": area,
                "action": action,
                "basis": basis,
                "expected_effect": effect,
            }
        )

    val = {k: (v[0] if v else None) for k, v in values.items()}
    yr = {k: (v[1] if v else None) for k, v in values.items()}

    if val.get("pupil_teacher_primary") is not None and (
        val["pupil_teacher_primary"] > medians["pupil_teacher_primary"]
    ):
        add(
            "Class size and teacher allocation",
            "Reallocate teachers and shared teaching materials toward the "
            "most crowded primary classrooms before buying new stock, and "
            "pair shared textbooks with the receiving classes.",
            basis_text(
                "Primary pupil-teacher ratio",
                val["pupil_teacher_primary"],
                yr["pupil_teacher_primary"],
                medians["pupil_teacher_primary"],
            ),
            "Smaller effective class sizes and fuller use of existing "
            "textbooks in the classrooms that need them most.",
        )
    if val.get("trained_teachers_primary") is not None and (
        val["trained_teachers_primary"] < medians["trained_teachers_primary"]
    ):
        add(
            "Teacher training",
            "Prioritise shared teacher training materials and peer coaching "
            "for primary teachers, reusing existing training stock across "
            "schools instead of buying new sets per school.",
            basis_text(
                "Trained primary teachers",
                val["trained_teachers_primary"],
                yr["trained_teachers_primary"],
                medians["trained_teachers_primary"],
            )
            + " percent",
            "More trained teachers using the same training materials, "
            "raising lesson quality without new purchases.",
        )
    if val.get("out_of_school_primary") is not None and (
        val["out_of_school_primary"] > medians["out_of_school_primary"]
    ):
        add(
            "Primary re-enrolment",
            "Direct reused and shared learning materials to outreach for "
            "out-of-school primary-age children, starting with the "
            "communities with the highest rates.",
            basis_text(
                "Children out of school, primary",
                val["out_of_school_primary"],
                yr["out_of_school_primary"],
                medians["out_of_school_primary"],
            )
            + " percent",
            "Returning learners arrive to classrooms that already have "
            "materials waiting, so re-enrolment turns into attendance.",
        )
    if val.get("out_of_school_lower_secondary") is not None and (
        val["out_of_school_lower_secondary"]
        > medians["out_of_school_lower_secondary"]
    ):
        add(
            "Lower secondary retention",
            "Reserve shared lower secondary textbooks and revision materials "
            "for students at risk of dropping out, tracked by subject.",
            basis_text(
                "Adolescents out of school, lower secondary",
                val["out_of_school_lower_secondary"],
                yr["out_of_school_lower_secondary"],
                medians["out_of_school_lower_secondary"],
            )
            + " percent",
            "Fewer adolescents leave for lack of materials, keeping lower "
            "secondary completion on track.",
        )
    if val.get("completion_primary") is not None and (
        val["completion_primary"] < medians["completion_primary"]
    ):
        add(
            "Foundational learning materials",
            "Pool and rotate foundational literacy and numeracy materials "
            "across primary classes, repairing rather than replacing worn "
            "copies.",
            basis_text(
                "Primary completion rate",
                val["completion_primary"],
                yr["completion_primary"],
                medians["completion_primary"],
            )
            + " percent",
            "More primary pupils complete the foundational stage with "
            "materials in hand.",
        )
    if val.get("enrollment_secondary_gross") is not None and (
        val["enrollment_secondary_gross"]
        < medians["enrollment_secondary_gross"]
    ):
        add(
            "Secondary access",
            "Share secondary textbooks across neighbouring schools on a "
            "rotation, and buy only the titles the shared pool cannot cover.",
            basis_text(
                "Secondary enrolment, gross",
                val["enrollment_secondary_gross"],
                yr["enrollment_secondary_gross"],
                medians["enrollment_secondary_gross"],
            )
            + " percent",
            "More secondary students get a textbook without buying a full "
            "new set for every school.",
        )
    if val.get("gov_exp_pct_gdp") is not None and (
        val["gov_exp_pct_gdp"] < medians["gov_exp_pct_gdp"]
    ):
        add(
            "Budget protection and reallocation",
            "Run a reallocation audit first: move idle stock to shortage "
            "classrooms and pause duplicate purchases until the audit closes.",
            basis_text(
                "Government education spending",
                val["gov_exp_pct_gdp"],
                yr["gov_exp_pct_gdp"],
                medians["gov_exp_pct_gdp"],
            )
            + " percent of GDP",
            "The existing budget covers more learners because idle stock is "
            "used before new spending.",
        )
    if efficiency_score is not None and efficiency_score < 30:
        add(
            "Spending efficiency audit",
            "Audit the lowest efficiency spending lines and shift funds "
            "toward shared and reused materials with the best completion "
            "return.",
            f"Efficiency score {efficiency_score:.1f} on a 0 to 100 scale, "
            "below the 30 point audit threshold",
            "Each unit of spending supports more completion, measured by a "
            "rising efficiency score.",
        )
    if val.get("literacy_youth") is not None and (
        val["literacy_youth"] < medians["literacy_youth"]
    ):
        add(
            "Youth literacy materials",
            "Circulate shared reading materials for youth literacy "
            "programmes, prioritising the districts with the lowest rates.",
            basis_text(
                "Youth literacy rate",
                val["literacy_youth"],
                yr["literacy_youth"],
                medians["literacy_youth"],
            )
            + " percent",
            "More young people practise reading with materials that already "
            "exist.",
        )

    # One "maintain" recommendation per country: name the strongest
    # indicator versus the SSA median, so a strong country still gets a
    # useful action instead of a near-empty panel.
    strengths = []
    for key, label, noun, unit in [
        ("trained_teachers_primary", "Trained primary teachers", "trained primary teacher share", " percent"),
        ("completion_primary", "Primary completion rate", "primary completion rate", " percent"),
        ("literacy_youth", "Youth literacy rate", "youth literacy rate", " percent"),
        ("enrollment_primary_gross", "Primary enrolment, gross", "primary enrolment rate", " percent"),
    ]:
        v = val.get(key)
        med = medians.get(key)
        if v is not None and med and med > 0 and v > med:
            strengths.append((v / med, key, label, noun, unit, v, med))
    if strengths:
        strengths.sort(key=lambda s: s[0], reverse=True)
        _, key, label, noun, unit, v, med = strengths[0]
        add(
            "Maintain what works",
            "Protect the " + noun + " that is already above the "
            "regional median: keep the current allocation and share the "
            "practice with districts that sit below the median, instead "
            "of spending new money on it.",
            basis_text(label, v, yr[key], med) + unit,
            "The strength stays funded and its practice spreads without "
            "new purchases.",
        )

    if not recs:
        completion = val.get("completion_primary")
        basis = (
            "No indicator sits on the weak side of the SSA median"
            + (
                f"; primary completion {completion:.2f} percent "
                f"(latest {yr['completion_primary']})"
                if completion is not None
                else ""
            )
        )
        add(
            "Sustain and share good practice",
            "Record which allocations work best and share surplus stock "
            "with neighbouring schools that report shortages.",
            basis,
            "Good practice spreads to schools in need without new purchases.",
        )
    if is_ssf:
        for rec in recs:
            rec["area"] = "Regional: " + rec["area"]
    return recs


def impact_estimate(group, country_name):
    """Impact scenario estimate for a focus country, or nulls otherwise."""
    if group is None:
        return {
            "money_saved_usd_estimate": None,
            "textbooks_saved_estimate": None,
            "learners_reached_estimate": None,
            "co2_avoided_kg_estimate": None,
            "note": (
                "Impact is estimated only for the two focus countries, "
                "Nigeria and Ghana. No estimate is reported for this country."
            ),
        }
    gov_value, gov_year = latest_by_column(
        group, "gov_exp_education_pct_gdp"
    )
    row = group[group["year"] == gov_year].iloc[0]
    gdp_pc = float(row["gdp_per_capita_usd"])
    population = float(row["population_total"])
    edu_spend = gov_value / 100.0 * gdp_pc * population
    money_saved = edu_spend * MATERIALS_SHARE * AVOIDABLE_SHARE
    textbooks = money_saved / TEXTBOOK_COST_USD
    learners = textbooks * LEARNERS_PER_TEXTBOOK
    co2 = textbooks * CO2_KG_PER_TEXTBOOK
    note = (
        "ESTIMATE, not a measured result. Scenario: reallocation through "
        "reuse, sharing, and repair avoids 10 percent of learning materials "
        f"spending. Inputs (all from the World Bank WDI panel): government "
        f"education spending {gov_value:.2f} percent of GDP in {gov_year}, "
        f"GDP per capita USD {gdp_pc:.2f} in {gov_year}, population "
        f"{int(population):,} in {gov_year}, giving education spending of "
        f"about USD {edu_spend:,.0f}. Assumptions: {MATERIALS_SHARE * 100:.0f} "
        "percent of education spending goes to learning materials; "
        f"{AVOIDABLE_SHARE * 100:.0f} percent of that materials spending is "
        "avoidable; USD 5.00 per textbook; one additional learner reached "
        "per reused textbook; 2.5 kg CO2e avoided per reprinted textbook "
        "not printed. Change any assumption and the estimate changes with it."
    )
    return {
        "money_saved_usd_estimate": round(money_saved, 2),
        "textbooks_saved_estimate": int(round(textbooks)),
        "learners_reached_estimate": int(round(learners)),
        "co2_avoided_kg_estimate": round(co2, 2),
        "note": note,
    }


def main():
    wide = pd.read_csv(WIDE_PATH)
    model = joblib.load(MODEL_PATH)
    with open(METRICS_PATH, encoding="utf-8") as handle:
        metrics = json.load(handle)

    groups = {iso: g.sort_values("year") for iso, g in wide.groupby("iso3")}

    # Latest values per indicator, per country, each with its own year.
    latest = {}
    for iso, group in groups.items():
        latest[iso] = {}
        for key, column in INDICATORS.items():
            latest[iso][key] = latest_by_column(group, column)

    # SSA medians of latest values across the 12 countries (SSF excluded).
    medians = {}
    for key in INDICATORS:
        vals = [
            latest[iso][key][0]
            for iso in latest
            if iso != "SSF" and latest[iso][key][0] is not None
        ]
        medians[key] = float(np.median(vals))

    # Composite prediction row per country: latest available value of each
    # feature. Year is set to the country's latest data year.
    predictions = {}
    actuals = {}
    notes = {}
    for iso, group in groups.items():
        latest_year = int(group["year"].max())
        row = {}
        for feature in FEATURES:
            if feature == "year":
                row[feature] = latest_year
            elif feature in INDICATORS.values():
                value, _ = latest_by_column(group, feature)
                row[feature] = value
            else:
                value, _ = latest_by_column(group, feature)
                row[feature] = value
        frame = pd.DataFrame([row])[FEATURES]
        raw_pred = float(model.predict(frame)[0])

        target_row = group[group["year"] == latest_year]
        actual = None
        if not target_row.empty:
            value = target_row.iloc[0][TARGET]
            if pd.notna(value):
                actual = float(value)
        actuals[iso] = actual
        if actual is not None:
            predictions[iso] = actual
            notes[iso] = "measured value"
        else:
            predictions[iso] = float(min(100.0, max(0.0, raw_pred)))
            if iso == "NGA":
                notes[iso] = (
                    "model estimate, out-of-sample extrapolation: no "
                    "measured lower secondary completion reported after "
                    "2010 (44.23% in 2010); Nigeria contributed one training "
                    "row (2010) only"
                )
            elif iso == "SSF":
                notes[iso] = (
                    "benchmark aggregate: model estimate for the regional "
                    "average, not a country prediction"
                )
            else:
                notes[iso] = (
                    "model estimate for the latest year: no measured lower "
                    "secondary completion reported for this year"
                )

    # Efficiency scores: log scaled completion per unit of spending.
    ratios = {}
    for iso in latest:
        gov = latest[iso]["gov_exp_pct_gdp"][0]
        if gov is None or gov <= 0:
            raise ValueError(f"No government spending value for {iso}")
        ratios[iso] = predictions[iso] / gov
    country_ratios = [ratios[iso] for iso in ratios if iso != "SSF"]
    log_min = math.log(min(country_ratios))
    log_max = math.log(max(country_ratios))
    efficiency = {
        iso: round(
            100.0
            * (math.log(ratios[iso]) - log_min)
            / (log_max - log_min),
            2,
        )
        for iso in ratios
    }

    order = ["NGA", "GHA"] + sorted(
        iso for iso in groups if iso not in ("NGA", "GHA", "SSF")
    ) + ["SSF"]
    countries = []
    for iso in order:
        group = groups[iso]
        name = str(group["country"].iloc[0])
        latest_year = int(group["year"].max())
        predicted = round(predictions[iso], 2)
        risk = round(min(100.0, max(0.0, 100.0 - predicted)), 2)
        indicators = {}
        for key in INDICATORS:
            value, year = latest[iso][key]
            if value is not None:
                indicators[key] = {
                    "value": round(value, 4),
                    "year": int(year),
                }
        values_for_rules = latest[iso]
        recs = build_recommendations(
            values_for_rules, medians, efficiency[iso], iso == "SSF"
        )
        impact = (
            impact_estimate(group, name)
            if iso in FOCUS
            else impact_estimate(None, name)
        )
        countries.append(
            {
                "iso3": iso,
                "country": name,
                "is_focus": iso in FOCUS,
                "latest_year": latest_year,
                "actual_completion": (
                    round(actuals[iso], 2)
                    if actuals[iso] is not None
                    else None
                ),
                "predicted_completion": predicted,
                "prediction_note": notes[iso],
                "risk_score": risk,
                "risk_band": risk_band(risk),
                "efficiency_score": efficiency[iso],
                "indicators": indicators,
                "recommendations": recs,
                "impact": impact,
            }
        )

    ssf_group = groups["SSF"]
    ssf_completion, ssf_comp_year = latest_by_column(
        ssf_group, TARGET
    )
    ssf_gov, ssf_gov_year = latest_by_column(
        ssf_group, "gov_exp_education_pct_gdp"
    )
    ssf_enr_p, ssf_enr_p_year = latest_by_column(
        ssf_group, "enroll_primary_gross"
    )
    ssf_enr_s, ssf_enr_s_year = latest_by_column(
        ssf_group, "enroll_secondary_gross"
    )

    # Out-of-time evaluation, reported honestly next to the random-split
    # figure. Written by src/time_split_eval.py; the shipped model is
    # unchanged by it.
    time_split = None
    ts_path = ROOT / "model" / "time_split_metrics.json"
    if ts_path.exists():
        with open(ts_path, encoding="utf-8") as handle:
            time_split = json.load(handle)

    method = (
        "Source: World Bank World Development Indicators (education series "
        "compiled from UNESCO Institute for Statistics), retrieved 28 Nov "
        "2026, 13 countries x years 2010 to 2024; see data/SOURCES.md. "
        "Model: " + metrics["algorithm"] + " trained on "
        + str(metrics["n_train"]) + " rows and tested on "
        + str(metrics["n_test"]) + " rows (random split, random_state 42), "
        "target lower secondary completion rate; SSF aggregate excluded "
        "from training and kept as a benchmark. Features with over 60 "
        "percent missing were dropped; remaining features were median "
        "imputed inside the pipeline. Predictions use a composite row of "
        "the latest available value of each feature per country; where a "
        "measured completion exists for the latest year it is reported "
        "instead of a model estimate. Efficiency score: 100 times "
        "(ln(predicted completion / gov education spending pct of GDP) "
        "minus ln(min ratio)) divided by (ln(max ratio) minus ln(min "
        "ratio)), ratios over the 12 countries. Risk score: 100 minus "
        "predicted completion; bands High 55 or above, Medium 35 to below "
        "55, Low below 35. Recommendations are rule based: a rule fires "
        "when a country's latest indicator value sits on the weak side of "
        "the SSA median of latest values across the 12 countries. Impact "
        "figures for Nigeria and Ghana are scenario ESTIMATES from stated "
        "assumptions, not measured results. Nigeria: no measured completion "
        "after 2010, one training row (2010) only, so its prediction is an "
        "out-of-sample extrapolation."
    )
    if time_split:
        method += (
            " Out-of-time check: the same pipeline trained on years up to "
            "2020 and tested on 2021 to 2024 scores test R2 "
            + f"{time_split['test_r2']:.3f}, MAE "
            + f"{time_split['test_mae']:.2f}, RMSE "
            + f"{time_split['test_rmse']:.2f} on "
            + f"{time_split['n_test']} rows. The 0.896 test R2 is the "
            "random-split figure, where rows from the same country in "
            "adjacent years sit on both sides of the split."
        )

    assumptions = [
        "Impact scenario: 10 percent of government education spending goes "
        "to learning materials (assumption, not a published figure).",
        "Impact scenario: 10 percent of that learning materials spending "
        "is avoidable through reuse, sharing, and repair (assumption).",
        "Impact scenario: USD 5.00 per textbook (assumption).",
        "Impact scenario: each reused textbook reaches one additional "
        "learner (assumption).",
        "Impact scenario: 2.5 kg CO2e avoided per reprinted textbook not "
        "printed (assumption).",
        "Prediction rows use the latest available value of each feature, "
        "so features in one prediction row come from different years; the "
        "latest value year is shown per indicator.",
        "Median imputation replaces missing feature values with the "
        "training median; countries with sparse recent data therefore lean "
        "more on the regional median.",
        "Efficiency uses the log of the completion per spending ratio, "
        "which dampens the effect of very low spending values; the score "
        "measures spending efficiency, not outcome level.",
    ]

    limitations = [
        "Nigeria contributes one training row (2010) only; its recent year "
        "prediction is out-of-sample extrapolation from other countries "
        "and must not be read as a measured value.",
        "The SSF aggregate is a regional average, not an independent "
        "country; it is excluded from training and shown as a benchmark.",
        "Five features were dropped for missingness above 60 percent, "
        "including both expenditure per student series and both net "
        "enrolment series, so the model cannot use them.",
        "Several series are stale: Ghana pupil-teacher ratios stop in "
        "2019, Ghana expenditure per student stops in 2014, Nigeria "
        "completion stops in 2010. Stale values are shown with their year.",
        "The model is trained on 106 country-year rows; with a small panel "
        "the test set has 22 rows, so test metrics have wide uncertainty.",
        "Impact figures are scenario estimates built on the assumptions "
        "listed above, not measured outcomes of a LearnLoop deployment.",
        "Nigeria GDP per capita fell sharply in 2024 (USD 1,084.16, from "
        "USD 2,138.76 in 2023) after the naira devaluation; the impact "
        "estimate for Nigeria uses the 2023 spending year and its GDP, "
        "not the 2024 outlier.",
    ]

    payload = {
        "generated": GENERATED_DATE,
        "retrieval_date": GENERATED_DATE,
        "model": {
            "name": metrics["model_name"],
            "algorithm": metrics["algorithm"],
            "target": TARGET,
            "features": metrics["features"],
            "n_train": metrics["n_train"],
            "n_test": metrics["n_test"],
            "train_r2": round(metrics["train_r2"], 4),
            "test_r2": round(metrics["test_r2"], 4),
            "test_mae": round(metrics["test_mae"], 4),
            "test_rmse": round(metrics["test_rmse"], 4),
            "cv_r2_mean": round(metrics["cv_r2_mean"], 4),
            "cv_r2_std": round(metrics["cv_r2_std"], 4),
            "time_split_test_r2": (
                round(time_split["test_r2"], 4) if time_split else None
            ),
            "time_split_test_mae": (
                round(time_split["test_mae"], 2) if time_split else None
            ),
            "time_split_test_rmse": (
                round(time_split["test_rmse"], 2) if time_split else None
            ),
            "time_split_n_test": (
                time_split["n_test"] if time_split else None
            ),
            "time_split_test_years": (
                time_split["test_years"] if time_split else None
            ),
        },
        "countries": countries,
        "regional": {
            "ssf_completion_latest": round(ssf_completion, 2),
            "ssf_year": int(ssf_comp_year),
            "ssf_gov_exp_pct_gdp": round(ssf_gov, 2),
            "ssf_gov_exp_pct_gdp_year": int(ssf_gov_year),
            "ssf_enrollment_primary_gross": round(ssf_enr_p, 2),
            "ssf_enrollment_primary_gross_year": int(ssf_enr_p_year),
            "ssf_enrollment_secondary_gross": round(ssf_enr_s, 2),
            "ssf_enrollment_secondary_gross_year": int(ssf_enr_s_year),
        },
        "method": method,
        "assumptions": assumptions,
        "limitations": limitations,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
    print(f"Wrote {OUTPUT_PATH} with {len(countries)} country entries.")
    for entry in countries:
        print(
            f"  {entry['iso3']} {entry['country']}: predicted "
            f"{entry['predicted_completion']}, risk {entry['risk_score']} "
            f"({entry['risk_band']}), efficiency "
            f"{entry['efficiency_score']}, {len(entry['recommendations'])} "
            "recommendations"
        )


if __name__ == "__main__":
    main()
