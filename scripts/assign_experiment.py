"""Pick the top 100 patients from the recall list and split them into a
called group and a control group, one of each from every pair of similar
patients. Run this ONCE, before any calls are made; the file it saves is
the experiment's pre-registration.

Run from the project root:  python scripts/assign_experiment.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RECALL_LIST = ROOT / "outputs" / "real" / "recall_list.csv"
OUT = ROOT / "outputs" / "real" / "experiment_assignment.csv"

TOP_N = 100   # 100 patients -> 50 pairs -> 50 called, 50 control
SEED = 42     # fixed, so the split can be reproduced and checked later

# Don't overwrite an assignment that already exists: calls may have started.
if OUT.exists():
    raise SystemExit(f"{OUT.name} already exists. Delete it only if no calls have been made.")

# 1. Top 100 by priority, highest first
ranked = pd.read_csv(RECALL_LIST)

#stop the script with a clear message if the list ever has fewer than 100 patients
if len(ranked) < TOP_N:
    raise SystemExit(f"Only {len(ranked)} eligible patients, need {TOP_N}.")

top = (ranked.sort_values("priority", ascending=False)
             .head(TOP_N)
             .reset_index(drop=True))

# 2. Pair neighbours by rank: rows 0-1 -> pair 0, rows 2-3 -> pair 1, ...
top["pair_id"] = top.index // 2

# 3. In each pair, flip a coin for which patient gets called
rng = np.random.default_rng(SEED)
top["arm"] = "control"
for pair_id, pair in top.groupby("pair_id"):
    called_row = rng.choice(pair.index)        # pick one of the two rows
    top.loc[called_row, "arm"] = "call"

# 4. Save the assignment
cols = ["patient_key", "pair_id", "arm", "churn_prob", "value", "priority",
        "recall_due", "days_overdue"]
top[cols].to_csv(OUT, index=False)

# 5. Check
print(top["arm"].value_counts())
print(f"Saved {len(top)} rows to {OUT}")