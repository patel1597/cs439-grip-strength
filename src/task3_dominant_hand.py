"""
This will predict dominant-hand grip (N) from non-dominant grip + body features.

Needs data/processed/nhanes_*.csv (run src/nhanes_pipeline.py first).
Writes results/task3_results.csv and figures/task3_*.png.
Run:  python src/task3_dominant_hand.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save figures without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_validate
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGS = ROOT / "figures"

FEATURES = ["nondom_grip", "age", "sex_M", "height_cm", "weight_kg"]
LABELS = ["Non-dominant grip", "Age", "Sex (M=1)", "Height (cm)", "Weight (kg)"]


def build_dataset():
    p = pd.read_csv(PROC / "nhanes_participants.csv")
    g = pd.read_csv(PROC / "nhanes_grip_trials.csv")

    best = g.groupby(["participant_id", "hand"])["force_N"].max().unstack("hand")
    df = p.merge(best, left_on="id", right_index=True)
    df = df[df["dominant_hand"].isin(["right", "left"])]  # drop "both"
    df = df.dropna(subset=["left", "right"])  # need both hands

    is_right = df["dominant_hand"] == "right"
    df["dom_grip"] = np.where(is_right, df["right"], df["left"])
    df["nondom_grip"] = np.where(is_right, df["left"], df["right"])
    df["sex_M"] = (df["sex"] == "M").astype(int)
    return df


def get_models():
    return {
        "Linear regression": make_pipeline(StandardScaler(), LinearRegression()),
        "Random Forest": RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1),
        "Gradient boosting": GradientBoostingRegressor(random_state=42),
        "k-NN": make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10)),
        "MLP": make_pipeline(
            StandardScaler(),
            MLPRegressor(hidden_layer_sizes=(64, 32), max_iter=1000, random_state=42),
        ),
    }


def main():
    RESULTS.mkdir(exist_ok=True)
    FIGS.mkdir(exist_ok=True)

    df = build_dataset()
    X, y = df[FEATURES], df["dom_grip"]
    print("people used:", len(df))

    base_rmse = np.sqrt(((y - df["nondom_grip"]) ** 2).mean())
    print(f"Baseline (dominant = non-dominant) RMSE: {base_rmse:.1f} N")

    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    rows = []
    for name, model in get_models().items():
        s = cross_validate(model, X, y, cv=cv,
                           scoring=("r2", "neg_root_mean_squared_error"))
        rows.append({
            "model": name,
            "R2": s["test_r2"].mean(),
            "R2_std": s["test_r2"].std(),
            "RMSE_N": -s["test_neg_root_mean_squared_error"].mean(),
        })
    results = pd.DataFrame(rows).round(3)
    results.to_csv(RESULTS / "task3_results.csv", index=False)
    print(results)

    # scatter: dominant vs non-dominant
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(df["nondom_grip"], df["dom_grip"], s=6, alpha=0.3)
    lim = [0, max(df["nondom_grip"].max(), df["dom_grip"].max()) * 1.05]
    ax.plot(lim, lim, "r--", label="y = x")
    ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("Non-dominant hand grip (N)")
    ax.set_ylabel("Dominant hand grip (N)")
    ax.set_title("Dominant vs non-dominant grip (NHANES adults)")
    ax.legend()
    fig.savefig(FIGS / "task3_dom_vs_nondom.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # feature importance (linear regression)
    best = get_models()["Linear regression"].fit(X, y)
    imp = permutation_importance(best, X, y, n_repeats=20, random_state=42,
                                 scoring="neg_root_mean_squared_error")
    order = imp.importances_mean.argsort()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.barh([LABELS[i] for i in order], imp.importances_mean[order],
            xerr=imp.importances_std[order])
    ax.set_xlabel("Increase in RMSE when feature is shuffled (N)")
    ax.set_title("Feature importance: dominant grip prediction")
    fig.savefig(FIGS / "task3_feature_importance.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()