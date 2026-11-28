#!/usr/bin/env python3
"""Out-of-time evaluation of the LearnLoop completion model.

The shipped model was picked by test R2 on a random train/test split, so
rows from the same country in adjacent years sit on both sides of the
split. This script measures the honest out-of-time figure: train the same
RandomForestRegressor pipeline (median imputation inside the pipeline,
300 trees, random_state 42, n_jobs 1) on country-years up to and including
2020, and test on 2021 to 2024. The SSF aggregate is excluded, exactly as
in training. The shipped model is NOT changed by this script; the numbers
are reported next to the random-split figure in the dashboard model panel
and in the deck.

Run from the repository root:
    python3 src/time_split_eval.py
Outputs: model/time_split_metrics.json
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "model_dataset.csv"
OUT_PATH = ROOT / "model" / "time_split_metrics.json"
TARGET = "target_completion_lower_secondary"
RANDOM_STATE = 42
CUTOFF_YEAR = 2020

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


def main():
    df = pd.read_csv(DATA_PATH)
    df = df[df["iso3"] != "SSF"].copy()
    train = df[df["year"] <= CUTOFF_YEAR]
    test = df[df["year"] > CUTOFF_YEAR]
    print(f"Time split: train years up to {CUTOFF_YEAR}: {len(train)} rows; "
          f"test years {CUTOFF_YEAR + 1} to 2024: {len(test)} rows.")
    print(f"Train countries: {sorted(train['iso3'].unique())}")
    print(f"Test countries: {sorted(test['iso3'].unique())}")

    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", RandomForestRegressor(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=1)),
    ])
    pipeline.fit(train[FEATURES], train[TARGET])
    pred = pipeline.predict(test[FEATURES])
    metrics = {
        "model": "RandomForestRegressor",
        "method": "Out-of-time split: train on country-years up to and "
                  "including 2020, test on 2021 to 2024. Same pipeline as "
                  "the shipped model (median imputation inside the "
                  "pipeline, 300 trees, random_state 42). SSF aggregate "
                  "excluded.",
        "train_years": f"up to {CUTOFF_YEAR}",
        "test_years": f"{CUTOFF_YEAR + 1} to 2024",
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "test_r2": float(r2_score(test[TARGET], pred)),
        "test_mae": float(mean_absolute_error(test[TARGET], pred)),
        "test_rmse": float(mean_squared_error(test[TARGET], pred) ** 0.5),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2)
    print(f"Out-of-time test R2: {metrics['test_r2']:.4f}")
    print(f"Out-of-time test MAE: {metrics['test_mae']:.2f}")
    print(f"Out-of-time test RMSE: {metrics['test_rmse']:.2f}")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
