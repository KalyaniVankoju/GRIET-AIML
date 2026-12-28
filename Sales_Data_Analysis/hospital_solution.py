import pandas as pd

# 1. Load the three CSVs and show raw row count and column names
raw = pd.read_csv("data/roll_25/hospital_opd.csv")
expected_dept = pd.read_csv("data/roll_25/expected_department_summary.csv")
expected_slot = pd.read_csv("data/roll_25/expected_busiest_slot.csv")

print("Raw row count:", len(raw))
print("Raw columns:", list(raw.columns))

# 2. Rebuild department visit counts and total fee sums
dept_summary = (
    raw.groupby("Department", as_index=False)
    .agg(
        Visits=("VisitID", "count"),
        TotalFeeINR=("FeeINR", "sum"),
    )
    .sort_values("Department")
    .reset_index(drop=True)
)

# 3. Find the busiest slot (ties resolved alphabetically)
slot_counts = (
    raw.groupby("Slot", as_index=False)
    .agg(Visits=("VisitID", "count"))
    .sort_values(["Visits", "Slot"], ascending=[False, True])
    .reset_index(drop=True)
)
busiest_slot = slot_counts.iloc[[0]].reset_index(drop=True)

# 4. Assert department summary matches expected target
expected_dept_sorted = (
    expected_dept.sort_values("Department").reset_index(drop=True)
)
pd.testing.assert_frame_equal(
    dept_summary, expected_dept_sorted, check_dtype=False
)
print("Department summary matches expected_department_summary.csv")

# 5. Assert busiest slot matches expected target
expected_slot_clean = expected_slot.reset_index(drop=True)
pd.testing.assert_frame_equal(
    busiest_slot, expected_slot_clean, check_dtype=False
)
print("Busiest slot matches expected_busiest_slot.csv")

# 6. Reconciliation checks
assert int(dept_summary["Visits"].sum()) == len(raw)
assert int(dept_summary["TotalFeeINR"].sum()) == int(raw["FeeINR"].sum())
print(
    f"Reconciliation passed: Visits={int(dept_summary['Visits'].sum())}, "
    f"TotalFeeINR={int(dept_summary['TotalFeeINR'].sum())}"
)