"""
Below wll build the cleaned NHANES 2011-2012 tables for the grip strength project.

Reads data/raw/{DEMO_G,BMX_G,MGX_G}.xpt and writes
data/processed/nhanes_participants.csv and nhanes_grip_trials.csv.

Run from anywhere:  python src/nhanes_pipeline.py
Units: force in N, height in cm, weight in kg, age in years, sex M/F.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

KG_TO_N = 9.80665


def load_raw():
    demo = pd.read_sas(RAW / "DEMO_G.xpt")
    bmx = pd.read_sas(RAW / "BMX_G.xpt")
    mgx = pd.read_sas(RAW / "MGX_G.xpt")
    return demo, bmx, mgx


def build_participants(demo, bmx, mgx):
    p = (
        demo[["SEQN", "RIAGENDR", "RIDAGEYR"]]
        .merge(bmx[["SEQN", "BMXHT", "BMXWT"]], on="SEQN")
        .merge(mgx[["SEQN", "MGD130"]], on="SEQN", how="left")
    )
    p.columns = ["id", "sex_code", "age", "height_cm", "weight_kg", "dom_code"]
    p["id"] = p["id"].astype(int)
    p["sex"] = p["sex_code"].map({1: "M", 2: "F"})
    p["dominant_hand"] = p["dom_code"].map({1: "right", 2: "left", 3: "both"})
    p["source"] = "NHANES"

    p = p[p["age"] >= 18]  # BHaM is adults only
    p = p.dropna(subset=["sex", "height_cm", "weight_kg"])
    return p[["source", "id", "age", "sex", "height_cm", "weight_kg", "dominant_hand"]]


def build_grip_trials(mgx, participant_ids):
    # keep people who tested at least one hand (status 3 = did not perform)
    mgx = mgx[mgx["MGDEXSTS"].isin([1, 2])]

    rows = []
    for h in (1, 2):
        for t in (1, 2, 3):
            d = mgx[["SEQN", "MGATHAND", f"MGXH{h}T{t}", f"MGXH{h}T{t}E"]].copy()
            d.columns = ["participant_id", "start_hand", "force_kg", "effort_flag"]
            d["trial"] = t
            # Assumption: hand 1 = the hand the test started with (MGATHAND:
            # 1 = right, 2 = left); hand 2 = the other hand.
            start_is_right = d["start_hand"] == 1
            if h == 1:
                d["hand"] = np.where(start_is_right, "right", "left")
            else:
                d["hand"] = np.where(start_is_right, "left", "right")
            rows.append(d)

    g = pd.concat(rows, ignore_index=True).dropna(subset=["force_kg"])
    g["participant_id"] = g["participant_id"].astype(int)
    g["force_N"] = g["force_kg"] * KG_TO_N
    g = g[g["effort_flag"] == 1]  # maximal effort only (2 = questionable)
    g = g[g["force_N"] > 0]  # drop impossible values
    g = g[g["participant_id"].isin(participant_ids)]
    return g[["participant_id", "hand", "trial", "force_N", "effort_flag"]]


def main():
    demo, bmx, mgx = load_raw()
    participants = build_participants(demo, bmx, mgx)
    grip = build_grip_trials(mgx, set(participants["id"]))

    OUT.mkdir(parents=True, exist_ok=True)
    participants.to_csv(OUT / "nhanes_participants.csv", index=False)
    grip.to_csv(OUT / "nhanes_grip_trials.csv", index=False)
    print(f"participants: {participants.shape}, grip_trials: {grip.shape}")


if __name__ == "__main__":
    main()