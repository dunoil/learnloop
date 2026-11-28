# LearnLoop

**Team 343 | 10Alytics Global Hackathon 2026 | Track: Education | SDG 12: Responsible Consumption and Production**

LearnLoop is an AI learning resource optimizer for schools in Sub-Saharan Africa, with a focus on Nigeria and Ghana. It helps schools use the learning materials they already have more efficiently, so scarce textbooks, devices, and printed resources reach the students and subjects that need them most.

## The problem

Many schools in Sub-Saharan Africa operate with limited learning resources. Textbooks, devices, and printed materials are scarce, unevenly distributed, and often underused in some classrooms while missing in others. Without a clear picture of what is available, what is being used, and where the gaps are, schools cannot plan purchases, sharing, or reuse effectively. The result is waste in some places and shortage in others, and students lose learning time.

## The solution

LearnLoop combines a simple data model with a clear dashboard:

1. Schools record what resources they have, where they are, and how often they are used.
2. A model estimates demand and identifies surplus, shortage, and reuse opportunities by subject, class, and school.
3. A dashboard shows those findings in plain language, with recommended actions such as share, reuse, repair, or buy only what is missing.

The goal is responsible consumption: use what exists first, share what is idle, and buy only what the evidence shows is needed.

## SDG 12 and the Education track

LearnLoop sits in the Education track and supports SDG 12, Responsible Consumption and Production, by reducing waste of learning materials and by making resource use more efficient in schools. It also supports learning outcomes, because better allocation means more students get access to the materials they need.

## Repository structure

```text
.
├── README.md               Project overview and setup
├── PROPOSAL.md             Full hackathon proposal
├── IMPACT.md               What we measure and how we measure it
├── LICENSE                 MIT License
├── .gitignore              Python, Node, data, and OS ignores
├── data/
│   ├── raw/                Source datasets as downloaded (see data/SOURCES.md)
│   └── processed/          Cleaned datasets used by the model
├── notebooks/              Analysis and modelling notebooks
├── src/                    Python source code for data prep and modelling
├── app/
│   ├── index.html          Dashboard entry point
│   ├── styles.css          Dashboard styles
│   ├── app.js              Dashboard logic
│   └── data/               Dashboard data files
├── model/                  Trained model artifacts and model card
├── docs/                   Supporting documentation
├── presentation/           Slide deck for the final presentation
└── video/                  Demo video and script
```

## How to run the notebook

TODO: Add the exact notebook filename and run order once the analysis notebook exists.

Planned steps:

1. Create a Python virtual environment and install the dependencies listed in the notebook or in `requirements.txt` once added.
2. Place the source datasets in `data/raw/` as described in `data/SOURCES.md`.
3. Open the analysis notebook in `notebooks/` with Jupyter and run the cells in order.
4. The notebook writes cleaned outputs to `data/processed/`.

## How to train the model

TODO: Add the exact training command, model type, and evaluation results once the model track has chosen and trained the model.

Planned steps:

1. Prepare the processed dataset from `data/processed/`.
2. Run the training script in `src/` (filename TODO).
3. Save the trained artifact and the evaluation report in `model/`.
4. Record the metrics in the model card in `model/` and in the README metrics section below. Do not report metrics until they are measured from a real run.

## Model metrics

TODO: Fill in once the model is trained and evaluated. No metrics are reported yet.

- Model type: TODO
- Evaluation metric: TODO
- Score: TODO
- Baseline for comparison: TODO
- Test set description: TODO

## How to open the dashboard locally

1. Open `app/index.html` directly in a browser, or serve the `app/` folder with a local static server, for example `python3 -m http.server` from inside `app/`.
2. The dashboard loads its data from `app/data/`.

TODO: Add the exact local URL and any setup step once the dashboard is built.

## GitHub Pages deployment

TODO: Add the live Pages URL once deployment is enabled.

Planned steps:

1. In the GitHub repository, go to Settings, then Pages.
2. Set the source to deploy from the `main` branch and the `/app` folder, or from the `main` branch root if the dashboard is moved, and save.
3. Wait for the deployment to finish, then open the Pages URL and check that the dashboard loads.
4. Record the live URL here: TODO (Pages URL).

## Data sources summary

All data sources are listed with their origin, licence, and access date in `data/SOURCES.md`.

TODO: Add a short summary table here once `data/SOURCES.md` is complete. Figures used in the proposal must come from that file, not from memory.

## Demo video

TODO: Add the demo video link once the video is recorded and uploaded.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for the full text.

## Team

Team 343, 10Alytics Global Hackathon 2026.

TODO: Add team member names, roles, and contact links once confirmed.
