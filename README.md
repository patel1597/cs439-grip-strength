# Grip Strength Estimation using Body and Hand Characteristics

CS 439 Fall 2026 - Rahil Patel and Hannah Melner

Predicts grip strength for prosthetic applications from body and hand measurements.
Models are trained on NHANES 2011-2012 (about 5,500 adults) and tested on the BHaM dataset (about 700 adults).
We have five models that run on every task (linear regression, random forest, gradient boosting, k-NN, MLP).

All code is in Jupyter notebooks in `notebooks/`. Run them **in numbered order**.

## Setup

Tested with Python 3.11+ (tested on 3.12).

```bash
git clone https://github.com/patel1597/cs439-grip-strength.git
cd cs439-grip-strength
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

There are two options to run our project. 
**Option A - VS Code/Jupyter Lab:** Open each notebook inside `notebooks/` in numbered order (01 to 09), select the .venv interpreter as the kernel, and choose Restart kernel and Run All.

**Option B - command line (to run all nine notebooks in order):**
```bash
cd notebooks
for nb in 0*.ipynb; do
  jupyter nbconvert --to notebook --execute --inplace "$nb" || break
done
```
The full run should take a few minutes. Also, something to note is that the notebooks use relative paths (`../data/...`), so they must run with `notebooks/` as the working directory. 

## Data

Everything needed is already in the repo, so nothing needs to be downloaded.

| Dataset | Files in `data/raw/` | Source |
|---|---|---|
| NHANES 2011-2012 | `DEMO_G.xpt`, `BMX_G.xpt`, `MGX_G.xpt` | CDC NHANES (free download) |
| BHaM | `Demographics.csv`, `HandImageMeasurements.csv` | Kaggle: BHaM Biomechanics Hand Modeling Dataset |

For the BHaM, we used only the two provided CSVs, not the hand images, since the full download is about 59 GB. The raw files are the original unmodified copies. Cleaned tables are written to `data/processed/`, model results to `results/`, and figures to `figures/`.

## How to run

Run the notebooks in this order (each one reads the files written by the earlier ones):

| # | Notebook | What it does | Owner |
|---|---|---|---|
| 01 | `01_nhanes_pipeline.ipynb` | Cleans NHANES, writes `nhanes_participants.csv` and `nhanes_grip_trials.csv` | Rahil |
| 02 | `02_bham_pipeline.ipynb` | Cleans BHaM, writes `bham_participants.csv` and `bham_hand_dimensions.csv` | Hannah |
| 03 | `03_task1_cross_dataset.ipynb` | Task 1: train on NHANES, test on BHaM; bias by sex and Welch t-test on residuals | Rahil |
| 04 | `04_task2_body_vs_hand.ipynb` | Task 2: body-only vs body + hand-dimension models (BHaM) | Hannah |
| 05 | `05_task3_dominant_hand.ipynb` | Task 3: dominant-hand grip from non-dominant grip + body (NHANES) | Rahil |
| 06 | `06_task4_pinch_prediction.ipynb` | Task 4: pinch strength from body + hand dimensions (BHaM) | Hannah |
| 07 | `07_ttest_nhanes_vs_bham.ipynb` | Welch t-tests of NHANES vs BHaM grip, overall and by age/sex | Hannah |
| 08 | `08_combined_results.ipynb` | Combines Tasks 1-4 into one table and an R² heatmap | Rahil |
| 09 | `09_model_improvements.ipynb` | Tuned and regularized models vs defaults (Tasks 1 and 2) | Both |

The order to run: run 01 and 02 first (either order). 03 to 07 need both and can run in any order. 08 must run after 03 to 06. Lastly, run 09 after 03.

## Conventions

- Force in newtons (N), height in cm, weight in kg, age in years, hand dimensions in cm.
- Sex is coded M/F in all processed tables.
- Adults only (age 18 and over). NHANES records ages above 80 as 80, so for Task 1 we also drop BHaM participants over 80 to match.
- Grip is taken as the dominant-hand maximum: best of up to three maximal trials in NHANES, the single maximal trial in BHaM.
- Cross-validation: 5 folds, shuffled, `random_state=42`. The scaling is done within scikit-learn pipelines, so it is fit only to the training folds.
- Evaluation: RMSE (N) and R^2, compared against the published benchmark R^2 = 0.67.

## Repository layout

```
data/raw/         original NHANES and BHaM files
data/processed/   cleaned tables written by the notebooks
notebooks/        analysis notebooks (run in numbered order)
results/          model results (CSV)
figures/          saved figures (PNG)
requirements.txt  Python packages
```

## Sources

- NHANES 2011-2012: National Center for Health Statistics, CDC. Demographics (DEMO_G), Body Measures (BMX_G) and Muscle Strength - Grip Test (MGX_G), https://wwwn.cdc.gov/nchs/nhanes/. Grip procedures: NHANES Muscle Strength Procedures Manual (CDC).
- BHaM: BHaM Biomechanics Hand Modeling dataset, Kaggle, https://doi.org/10.34740/kaggle/ds/7895310 (CC BY 4.0). Dataset paper: bioRxiv, https://doi.org/10.1101/2025.08.21.671503.

## Results

The final combined results are in `results/combined_best_by_setting.csv` and the R^2 heatmap is in `figures/`.
Smaller sub-task figures are in the figures folder as well, and the results are saved in the `results/` folder.

## References

- National Center for Health Statistics, CDC. NHANES 2011-2012: Demographics (DEMO_G), Body Measures (BMX_G), Muscle Strength - Grip Test (MGX_G). https://wwwn.cdc.gov/nchs/nhanes/
- NHANES Muscle Strength Procedures Manual, CDC.
- BHaM Biomechanics Hand Modeling dataset, Kaggle. https://doi.org/10.34740/kaggle/ds/7895310 (CC BY 4.0)
- BHaM dataset paper, bioRxiv. https://doi.org/10.1101/2025.08.21.671503
- Sayadizadeh, M., Daliri, M., Rahimi, M., Salehipour, P., Sadeghi, M., Khaje Mozafari, J., Moradi, A. (2024). Grip and pinch strength prediction models based on hand anthropometric parameters: an analytic cross-sectional study. BMC Musculoskeletal Disorders, 25, 809. https://doi.org/10.1186/s12891-024-07914-z
- scikit-learn user guide, ensemble methods (random forest, gradient boosting). https://scikit-learn.org/stable/modules/ensemble.html
- scikit-learn user guide, nearest neighbors. https://scikit-learn.org/stable/modules/neighbors.html
- scikit-learn user guide, linear models (ridge, lasso, elastic net). https://scikit-learn.org/stable/modules/linear_model.html
- scikit-learn user guide, neural network models (MLP). https://scikit-learn.org/stable/modules/neural_networks_supervised.html
- scikit-learn user guide, tuning hyperparameters (GridSearchCV). https://scikit-learn.org/stable/modules/grid_search.html
- scikit-learn example, nested versus non-nested cross-validation. https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html
- scikit-learn user guide, permutation feature importance. https://scikit-learn.org/stable/modules/permutation_importance.html
- scikit-learn, common pitfalls (data leakage and pipelines). https://scikit-learn.org/stable/common_pitfalls.html
- SciPy, Welch's t-test (ttest_ind, equal_var=False). https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html
- SciPy, paired t-test (ttest_rel). https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html
- - Raschka, S., Liu, Y. (H.), & Mirjalili, V. (2022). Machine Learning with PyTorch and Scikit-Learn. Packt Publishing. ISBN 978-1801819312.
- ECE 472 article: Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. Advances in Neural Information Processing Systems, 25, 1097–1105. (ReLU, fully connected layers, and backpropagation behind our MLP) https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html
- ECE 472 supplementary textbook: Glassner, A. (2021). Deep Learning: A Visual Approach. No Starch Press. (Ch. 13 Neural Networks, Ch. 14 Backpropagation) https://nostarch.com/deep-learning-visual-approach
