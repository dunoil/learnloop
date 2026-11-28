# src

Python source code for LearnLoop modelling.

- `train_model.py`: trains Ridge, RandomForestRegressor, and GradientBoostingRegressor on `data/model_dataset.csv` (SSF aggregate excluded), picks the best by test R2, and writes `model/learnloop_model.joblib`, `model/metrics.json`, and `model/feature_importance.csv`.
- `generate_outputs.py`: builds `app/data/model_outputs.json` from the trained model and `data/processed/education_indicators_wide.csv` (predictions, efficiency and risk scores, rule-based recommendations, impact estimates for Nigeria and Ghana).

Run from the repository root with `PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages` (see `requirements.txt` and `model/README.md`).
