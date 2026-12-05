# Grip Strength Estimation using Body and Hand Characteristics

CS 439 Fall 2026 - Rahil Patel and Hannah Melner

Predicts grip strength for prosthetic applications from body and hand measurements.
Models are trained on NHANES 2011-2012 (about 5,500 adults) and tested on the BHaM dataset (about 700 adults).

All code is in Jupyter notebooks in `notebooks/`. Run them **in numbered order**.

## Setup

Tested with Python 3.12.

```bash
git clone https://github.com/patel1597/cs439-grip-strength.git
cd cs439-grip-strength
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then open the notebooks in VS Code (select the `.venv` interpreter as the kernel) or run `jupyter lab` from the repo folder.
Open each notebook from inside `notebooks/` - paths are relative (`../data/...`).

## Data

Everything needed is already in the repo, so nothing has to be downloaded.

| Dataset | Files in `data/raw/` | Source |
|---|---|---|
| NHANES 2011-2012 | `DEMO_G.xpt`, `BMX_G.xpt`, `MGX_G.xpt` | CDC NHANES (free download) |
| BHaM | `Demographics.csv`, `HandImageMeasurements.csv` | Kaggle: BHaM Biomechanics Hand Modeling Dataset |

Cleaned tables are written to `data/processed/`, model results to `results/`, and figures to `figures/`.

## How to run

Run the notebooks in this order (each one reads the files written by the earlier ones):

| # | Notebook | What it does | Owner |
|---|---|---|---|
| 01 | `01_nhanes_pipeline.ipynb` | Cleans NHANES, writes `nhanes_participants.csv` and `nhanes_grip_trials.csv` | Rahil |
| 02 | `task2_bham.ipynb` (BHaM pipeline) | Cleans BHaM, writes `bham_participants.csv` and `bham_hand_dimensions.csv` | Hannah |
| 03 | Task 1: train on NHANES, test on BHaM | Not yet written | Rahil |
| 04 | `task2_body_vs_hand.ipynb` | Task 2: body-only vs body + hand-dimension models (BHaM) | Hannah |
| 05 | `05_task3_dominant_hand.ipynb` | Task 3: dominant-hand grip from non-dominant grip + body (NHANES) | Rahil |
| 06 | `task4_pinch_prediction.ipynb` | Task 4: pinch strength from body + hand dimensions (BHaM) | Hannah |

Hannah's notebooks will be renamed to the numbered scheme (02, 04, 06) in a later update.
Notebooks 01 and 02 can be run in either order; both must run before 03.

Every notebook should run top to bottom with *Restart kernel and Run All*. Saved outputs are kept in the notebooks.

## Conventions

- Force in newtons (N), height in cm, weight in kg, age in years, hand dimensions in cm.
- Sex coded M/F in the NHANES tables. BHaM tables currently use 1/2 (to be aligned before Task 1).
- Adults only (age 18 and over). NHANES ages are top-coded at 80.
- Cross-validation: 5 folds, `random_state=42`.
- Evaluation: RMSE (N) and R^2, compared against the published benchmark R^2 = 0.67.

## Assumptions and notes

- NHANES grip: "hand 1" is taken to be the hand the test started with (`MGATHAND`); the CDC documentation does not map hand 1/2 to right/left explicitly.
- NHANES trials flagged as questionable effort are dropped. Each person's grip per hand is their maximum remaining trial.
- Task 3 drops people who reported using both hands equally, or who were not tested on both hands.

## Repository layout

```
data/raw/         original NHANES and BHaM files
data/processed/   cleaned tables written by the notebooks
notebooks/        analysis notebooks (run in numbered order)
results/          model results (CSV)
figures/          saved figures (PNG)
requirements.txt  Python packages
```

## Status

- [x] NHANES pipeline (01)
- [x] BHaM pipeline (02)
- [ ] Task 1: NHANES to BHaM grip prediction (03)
- [x] Task 2, Task 3, Task 4 first versions
- [ ] NHANES vs BHaM statistical test
- [ ] Final report and video
