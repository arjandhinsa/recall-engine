"""Turn the 50 'call' patients from the experiment assignment back into
real patients, so staff can phone them. Re-hashes Pat_RefNo from the raw
PatientExport with the same salt, then joins on patient_key.

Output contains real names: it stays on this drive, never committed or shared.
Control patients are NOT re-identified: staff must not contact them.

Run from the project root:  python scripts/make_call_list.py
"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.pseudonymise import _salt, hash_id   # same salt + hash as the pipeline

ASSIGNMENT = ROOT / "outputs" / "real" / "experiment_assignment.csv"
RAW_PATIENTS = ROOT / "data_raw" / "new_data" / "PatientExport.xlsx"
OUT = ROOT / "outputs" / "real" / f"CALL_LIST_{date.today():%Y-%m-%d}.csv"

# 1. The 50 patients to call, highest priority first
assign = pd.read_csv(ASSIGNMENT)
to_call = (assign[assign["arm"] == "call"]
           .sort_values("priority", ascending=False)
           .reset_index(drop=True))

# 2. Raw patients: rebuild patient_key from Pat_RefNo with the same salt
salt = _salt()
patients = pd.read_excel(RAW_PATIENTS, usecols=["Pat_RefNo", "Title", "FirstName", "LastName"])
patients["patient_key"] = patients["Pat_RefNo"].map(lambda v: hash_id(v, salt))

# 3. Join, and check nobody went missing
calls = to_call.merge(patients, on="patient_key", how="left")
missing = calls["Pat_RefNo"].isna().sum()
if missing:
    print(f"WARNING: {missing} patients could not be matched. Check the salt hasn't changed.")

# 4. Staff-friendly sheet, with columns for them to fill in
calls.insert(0, "call_order", range(1, len(calls) + 1))
calls["date_called"] = ""
calls["reached_yn"] = ""
calls["booked_yn"] = ""
calls["notes"] = ""
cols = ["call_order", "Pat_RefNo", "Title", "FirstName", "LastName",
        "recall_due", "days_overdue",
        "date_called", "reached_yn", "booked_yn", "notes", "patient_key"]
calls[cols].to_csv(OUT, index=False)

print(f"{len(calls)} patients written to {OUT.name} ({missing} unmatched)")