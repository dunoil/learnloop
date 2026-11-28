"""Train the LearnLoop completion model.

Team 343, 10Alytics Global Hackathon 2026. Product: LearnLoop, an AI learning
resource optimizer for schools in Sub-Saharan Africa (focus Nigeria and Ghana),
Track Education under SDG 12.

What this script does
---------------------
1. Loads data/model_dataset.csv (120 country-year rows with a measured lower
   secondary completion rate, target column target_completion_lower_secondary).
2. Excludes the Sub-Saharan Africa aggregate (iso3 SSF, 14 rows) from training.
   SSF is a regional average of the same countries, not an independent country,
   so it is kept as a benchmark only.
3. Drops features with more than 60 percent missing values in the 120 model
   rows, and median-imputes the features that remain. The choice is documented
   in FEATURES_DROPPED and in the module docstring of the notebook.
4. Splits the remaining 106 rows into train and test with a fixed
   random_state of 42 (stratify is not possible on a continuous target).
5. Trains three models (Ridge baseline, RandomForestRegressor,
   GradientBoostingRegressor), picks the best by test R2, and saves the winning
   pipeline, metrics, and feature importances.

Missing value policy
--------------------
Features dropped (more than 60 percent missing in the 120 model rows):
- exp_per_student_secondary_pct_gdp_pc, 77.5 percent missing
- enroll_secondary_net, 75.0 percent missing
- enroll_primary_net, 65.0 percent missing
- pupil_teacher_secondary, 63.3 percent missing
- exp_per_student_primary_pct_gdp_pc, 62.5 percent missing
Dropping is preferred to imputing here because, with over 60 percent missing,
an imputed value would be mostly invented and would carry almost no signal
about the country-year it stands for.

Features kept and median-imputed (missingness in brackets):
- literacy_adult_pct, 60.0 percent (kept: the rule drops only features with
  strictly more than 60 percent missing)
- literacy_youth_pct, 55.8 percent
- trained_teachers_secondary_pct, 51.7 percent
- pupil_teacher_primary, 46.7 percent
- out_of_school_lower_secondary_pct, 42.5 percent
- out_of_school_primary_pct, 30.8 percent
- trained_teachers_primary_pct, 28.3 percent
- enroll_secondary_gross, 25.0 percent
- completion_primary_pct, 5.8 percent
- gov_exp_education_pct_gdp, 4.2 percent
- gov_exp_education_pct_gov_exp, 3.3 percent
- enroll_primary_gross, 0.8 percent
- year and gdp_per_capita_usd, 0.0 percent
Median imputation is used because medians are robust to the outliers in this
small panel, and the imputer is fitted on the training split only (inside the
scikit-learn Pipeline) so no test information leaks into training.

Headcount columns (pupils_primary, pupils_secondary, population_ages_0_14,
population_total) are not used as features: they measure country size, not
education system performance, and would let the model key on size instead of
rates. Year is kept as a feature because completion trends over time are part
of the signal.

Run from the repository root:
    PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages \
        python3 src/train_model.py
Outputs: model/learnloop_model.joblib, model/metrics.json,
model/feature_importance.csv.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "model_dataset.csv"
MODEL_DIR = ROOT / "model"
TARGET = "target_completion_lower_secondary"
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Features used by the model, in fixed order. The list is also written to
# model/metrics.json and to app/data/model_outputs.json so the dashboard and
# the model card always agree with the trained artifact.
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

# Features dropped for missingness above 60 percent, with the missingness
# measured on the 120 rows of data/model_dataset.csv (see data/DATA-SUMMARY.md).
FEATURES_DROPPED = {
    "exp_per_student_secondary_pct_gdp_pc": 77.5,
    "enroll_secondary_net": 75.0,
    "enroll_primary_net": 65.0,
    "pupil_teacher_secondary": 63.3,
    "exp_per_student_primary_pct_gdp_pc": 62.5,
}


def build_models():
    """Return the candidate models as name to Pipeline mappings."""
    return {
        "Ridge": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", Ridge(alpha=1.0, random_state=RANDOM_STATE)),
            ]
        ),
        "RandomForestRegressor": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=300,
                        random_state=RANDOM_STATE,
                        # Single threaded on purpose: with n_jobs=-1 the
                        # tree averaging order varies between runs and the
                        # saved metrics differ in the last bits. n_jobs=1
                        # makes a rerun reproduce metrics.json exactly.
                        n_jobs=1,
                    ),
                ),
            ]
        ),
        "GradientBoostingRegressor": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                (
                    "model",
                    GradientBoostingRegressor(random_state=RANDOM_STATE),
                ),
            ]
        ),
    }


def evaluate(pipeline, X_train, y_train, X_test, y_test):
    """Fit one pipeline and return its metrics dictionary."""
    pipeline.fit(X_train, y_train)
    pred_train = pipeline.predict(X_train)
    pred_test = pipeline.predict(X_test)
    cv_scores = cross_val_score(
        pipeline, X_train, y_train, cv=5, scoring="r2"
    )
    return {
        "train_r2": float(r2_score(y_train, pred_train)),
        "test_r2": float(r2_score(y_test, pred_test)),
        "test_mae": float(mean_absolute_error(y_test, pred_test)),
        "test_rmse": float(
            mean_squared_error(y_test, pred_test) ** 0.5
        ),
        "cv_r2_mean": float(cv_scores.mean()),
        "cv_r2_std": float(cv_scores.std()),
    }


def feature_importance(pipeline, feature_names):
    """Return a DataFrame of feature importances for the fitted pipeline.

    Tree models expose feature_importances_; the Ridge baseline exposes
    coefficients, whose absolute values are used. Importances are normalised
    to shares of the total so models can be compared on the same scale.
    """
    model = pipeline.named_steps["model"]
    if hasattr(model, "feature_importances_"):
        values = np.asarray(model.feature_importances_, dtype=float)
    elif hasattr(model, "coef_"):
        values = np.abs(np.asarray(model.coef_, dtype=float))
    else:
        raise TypeError("Model has no feature_importances_ or coef_")
    frame = pd.DataFrame(
        {"feature": feature_names, "importance": values}
    ).sort_values("importance", ascending=False)
    frame["share_pct"] = 100.0 * frame["importance"] / frame["importance"].sum()
    return frame.reset_index(drop=True)


def main():
    df = pd.read_csv(DATA_PATH)
    n_rows_total = len(df)
    # Missingness is measured on the full 120 row panel, before SSF is
    # excluded, because the drop rule (over 60 percent missing) is defined
    # on the model dataset as delivered. See data/DATA-SUMMARY.md.
    missing = df[FEATURES].isna().mean() * 100
    print("Missingness in kept features, full 120 row panel (percent):")
    for name in FEATURES:
        print(f"  {name}: {missing[name]:.1f}")
    n_ssf = int((df["iso3"] == "SSF").sum())
    df = df[df["iso3"] != "SSF"].copy()
    print(f"Loaded {n_rows_total} rows; excluded {n_ssf} SSF aggregate rows.")
    print(f"Training panel: {len(df)} rows from {df['iso3'].nunique()} countries.")

    X = df[FEATURES]
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )
    print(f"Train rows: {len(X_train)}, test rows: {len(X_test)}.")

    results = {}
    fitted = {}
    for name, pipeline in build_models().items():
        metrics = evaluate(pipeline, X_train, y_train, X_test, y_test)
        results[name] = metrics
        fitted[name] = pipeline
        print(
            f"{name}: train R2 {metrics['train_r2']:.4f}, "
            f"test R2 {metrics['test_r2']:.4f}, "
            f"test MAE {metrics['test_mae']:.2f}, "
            f"test RMSE {metrics['test_rmse']:.2f}, "
            f"CV R2 {metrics['cv_r2_mean']:.4f} +- {metrics['cv_r2_std']:.4f}"
        )

    best_name = max(results, key=lambda k: results[k]["test_r2"])
    best_metrics = results[best_name]
    best_pipeline = fitted[best_name]
    print(f"Best model by test R2: {best_name} ({best_metrics['test_r2']:.4f}).")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipeline, MODEL_DIR / "learnloop_model.joblib")

    metrics_payload = {
        "model_name": "LearnLoop completion model",
        "algorithm": best_name,
        "target": TARGET,
        "features": FEATURES,
        "features_dropped_missing_over_60pct": FEATURES_DROPPED,
        "n_rows_total": n_rows_total,
        "n_ssf_excluded": n_ssf,
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "train_r2": best_metrics["train_r2"],
        "test_r2": best_metrics["test_r2"],
        "test_mae": best_metrics["test_mae"],
        "test_rmse": best_metrics["test_rmse"],
        "cv_r2_mean": best_metrics["cv_r2_mean"],
        "cv_r2_std": best_metrics["cv_r2_std"],
        "all_models": results,
    }
    with open(MODEL_DIR / "metrics.json", "w", encoding="utf-8") as handle:
        json.dump(metrics_payload, handle, indent=2)

    importance = feature_importance(best_pipeline, FEATURES)
    importance.to_csv(
        MODEL_DIR / "feature_importance.csv", index=False
    )
    print("Top features:")
    for _, row in importance.head(5).iterrows():
        print(f"  {row['feature']}: {row['share_pct']:.1f}%")
    print("Saved model/learnloop_model.joblib, model/metrics.json, "
          "model/feature_importance.csv.")


if __name__ == "__main__":
    main()
