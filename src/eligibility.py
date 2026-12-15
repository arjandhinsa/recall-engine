"""Who is actually worth calling right now?

A recall list should only hold patients who are:
  1. due      their recall date has passed
  2. not already booked in for a future appointment
  3. not so long overdue that a call is pointless
"""

import pandas as pd

# Longest a patient can be overdue and still be called.
MAX_OVERDUE_DAYS = 730

# 0 = only patients whose recall date has already passed.
LEAD_DAYS = 0

# A future appointment with one of these words in its Status is not a booking.
DEAD_STATUS_WORDS = ("cancel", "dna", "did not attend", "no show", "deleted")

# VisionPlus writes 1900-01-01 when a patient has no recall date.
PLACEHOLDER_DATE = pd.Timestamp("1901-01-01")


def recall_due_dates(cohort, rx):
    """The date each patient's recall falls due: the LATER of the practice
    system's recall date and last completed visit + recall interval."""
    from_last_visit = cohort["index_visit"] + pd.to_timedelta(cohort["ReaMonths"] * 30, unit="D")

    real_dates = rx[rx["ReDate"] > PLACEHOLDER_DATE]
    from_system = real_dates.groupby("patient_key")["ReDate"].max()
    from_system = from_system.reindex(cohort.index)

    both = pd.concat([from_last_visit, from_system], axis=1)
    return both.max(axis=1)


def booked_ahead(appointments, as_of):
    """Patient keys with a live appointment dated after `as_of`."""
    future = appointments[appointments["AppointDate"] > as_of]
    status = future["Status"].astype(str).str.lower()
    dead = status.apply(lambda s: any(word in s for word in DEAD_STATUS_WORDS))
    return set(future.loc[~dead, "patient_key"])


def build_eligibility(cohort, rx, appointments, as_of,
                      max_overdue_days=MAX_OVERDUE_DAYS, lead_days=LEAD_DAYS):
    """One row per scored patient, saying whether they belong on the call list."""
    out = pd.DataFrame(index=cohort.index)
    out["recall_due"] = recall_due_dates(cohort, rx)
    out["days_overdue"] = (as_of - out["recall_due"]).dt.days

    out["is_due"] = out["days_overdue"] >= -lead_days
    out["booked_ahead"] = out.index.isin(booked_ahead(appointments, as_of))
    out["too_long_gone"] = out["days_overdue"] > max_overdue_days
    out["eligible"] = out["is_due"] & ~out["booked_ahead"] & ~out["too_long_gone"]

    due = out["is_due"]
    not_booked = due & ~out["booked_ahead"]
    funnel = {
        "scored": len(out),
        "due": int(due.sum()),
        "due_and_not_booked": int(not_booked.sum()),
        "eligible": int(out["eligible"].sum()),
    }
    return out, funnel