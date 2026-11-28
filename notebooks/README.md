# notebooks

Analysis and modelling notebooks, both executed end to end with outputs committed.

- `01_data_cleaning_eda.ipynb`: loads the processed panels, verifies the cleaning steps, quantifies missingness, and explores the headline indicators.
- `02_model_development.ipynb`: feature policy, model comparison, metrics, feature importance, predictions, efficiency and risk derivation, and the Nigeria and Ghana impact estimates. Its last cells verify that the notebook numbers match `model/metrics.json` and `app/data/model_outputs.json`.

Run in order from `notebooks/` with `jupyter nbconvert --to notebook --execute <notebook> --output <notebook>`. Dependencies: `requirements.txt`.
