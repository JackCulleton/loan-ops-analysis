"""
Weekly SLA report (adapted)

Adapted from weekly_sla_report_original.py, a script inherited from a former colleague.

Changes made:
1. Fixed the column-name typo that caused KeyError: 'recieved_date' -> 'received_date'.
2. Moved the report date and an optional product filter into settings at the top,
   so the script can be rerun each week without editing the code below.
3. The output folder is created if it is missing (the original saved to a
   'reports/' folder that did not exist).

Run from the project's main folder:
    python adapted_script/weekly_sla_report_adapted.py
"""
import os

import pandas as pd

# ---------- Settings ----------
CASES_FILE = "data/loan_cases.csv"
OUTPUT_FOLDER = "output"
OUTPUT_FILE = "weekly_sla_report.xlsx"
REPORT_DATE = pd.Timestamp("2026-11-30")   # change each week
PRODUCTS = []                               # e.g. ["Home Loan", "Car Loan"]; empty list = all products


def load_and_clean(path):
    df = pd.read_csv(path).drop_duplicates()
    df["product"] = df["product"].str.strip().str.title()

    # Dates come in two formats: 2026-07-03 and 03/07/2026
    iso = pd.to_datetime(df["received_date"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df["received_date"], format="%d/%m/%Y", errors="coerce")
    df["received_date"] = iso.fillna(dmy)
    df["completed_date"] = pd.to_datetime(df["completed_date"])
    return df


def build_report(df):
    if PRODUCTS:
        df = df[df["product"].isin(PRODUCTS)]

    # Open cases have no completed date, so age them up to the report date
    df = df.assign(
        age_days=(df["completed_date"].fillna(REPORT_DATE) - df["received_date"]).dt.days
    )
    df["breached_sla"] = df["age_days"] > df["sla_days"]

    report = df.groupby("product").agg(
        cases=("case_id", "count"),
        breaches=("breached_sla", "sum"),
    )
    report["breach_rate"] = (report["breaches"] / report["cases"] * 100).round(1)
    return report.sort_values("breach_rate", ascending=False)


def main():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    df = load_and_clean(CASES_FILE)
    report = build_report(df)
    print(f"Weekly SLA report as at {REPORT_DATE.date()}")
    print(report)

    out_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILE)
    report.to_excel(out_path, sheet_name="By product")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
