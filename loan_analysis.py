"""
Loan operations analysis (synthetic data)

Reads a messy export of loan cases, cleans it, adds turnaround and SLA columns,
summarises volume, turnaround, backlog, errors and SLA breaches, then saves
tables to Excel and charts to PNG.

Run from this folder:
    python loan_analysis.py
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

# ---------- Settings ----------
#creating the variables  

CASES_FILE = "data/loan_cases.csv"
OFFICERS_FILE = "data/officers.xlsx"
OUTPUT_FOLDER = "output"
REPORT_DATE = pd.Timestamp("2026-11-30")   # the "as at" date for open cases
OPEN_STATUSES = ["Pending", "In Review"]



# ---------- 1. Load ----------
#load data from the files
#cases are for the loan data and officers are for the staff assigned to it
def load_data():
    cases = pd.read_csv(CASES_FILE)
    officers = pd.read_excel(OFFICERS_FILE)
    return cases, officers


# ---------- 2. Inspect ----------
#inspecting the raw messy data in a format that we want.
def inspect(df):
    print("Rows, columns:", df.shape)
    print("Duplicate rows:", df.duplicated().sum())
    print("Blanks per column:")
#count total amount of missing values in each column and print it out
    print(df.isna().sum())
    print()


# ---------- 3. Clean ----------
def clean(cases):
    df = cases.drop_duplicates().copy()

    # Text: remove extra spaces and use consistent capitals
    df["product"] = df["product"].str.strip().str.title()

    # Numbers stored as text, e.g. "45,000"
    df["loan_amount"] = pd.to_numeric(df["loan_amount"].astype(str).str.replace(",", ""))

    # Dates arrive in two formats: 2026-07-03 and 03/07/2026
    iso = pd.to_datetime(df["received_date"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df["received_date"], format="%d/%m/%Y", errors="coerce")
    df["received_date"] = iso.fillna(dmy)
    df["completed_date"] = pd.to_datetime(df["completed_date"])

    # Blanks
    df["channel"] = df["channel"].fillna("Unknown")
    df["officer_id"] = df["officer_id"].fillna("Unassigned")
    return df


# ---------- 4. Merge ----------
def add_team(df, officers):
    # Like XLOOKUP: bring each officer's team onto their cases
    merged = df.merge(officers[["officer_id", "team"]], on="officer_id", how="left")
    merged["team"] = merged["team"].fillna("Unassigned")
    return merged


# ---------- 5. New columns ----------
def add_columns(df):
    df["tat_days"] = (df["completed_date"] - df["received_date"]).dt.days
    # Open cases have no completed date, so measure their age up to the report date
    df["age_days"] = (df["completed_date"].fillna(REPORT_DATE) - df["received_date"]).dt.days
    df["is_open"] = df["status"].isin(OPEN_STATUSES)
    df["breached_sla"] = df["age_days"] > df["sla_days"]
    df["has_error"] = df["error_flag"] == "Y"
    df["month"] = df["received_date"].dt.to_period("M").astype(str)
    return df


# ---------- 6. Summarise ----------
def summarise(df):
    tables = {}

    tables["By month"] = df.groupby("month").agg(
        cases=("case_id", "count"),
        breach_rate=("breached_sla", "mean"),
        error_rate=("has_error", "mean"),
    ).round(3)

    tables["TAT by product"] = df.groupby("product")["tat_days"].agg(
        cases="count",
        mean="mean",
        median="median",
        p90=lambda s: s.quantile(0.9),
    ).round(1)

    tables["Breach rate month x product"] = df.pivot_table(
        index="month", columns="product", values="breached_sla", aggfunc="mean"
    ).round(2)

    tables["By team"] = df.groupby("team").agg(
        cases=("case_id", "count"),
        error_rate=("has_error", "mean"),
        avg_rework=("rework_count", "mean"),
    ).round(3)

    # Backlog: cases still open on the report date (a filter)
    backlog = df[df["is_open"]]
    tables["Backlog"] = backlog.groupby("product").agg(
        open_cases=("case_id", "count"),
        past_sla=("breached_sla", "sum"),
    )

    # Outliers: the slowest 1% of completed cases
    cutoff = df["tat_days"].quantile(0.99)
    tables["Outliers"] = df[df["tat_days"] > cutoff].sort_values("tat_days", ascending=False)[
        ["case_id", "product", "team", "received_date", "completed_date", "tat_days", "sla_days"]
    ]
    return tables


# ---------- 7. Charts ----------
def make_charts(tables):
    # Line chart for a trend over time
    breach = tables["Breach rate month x product"] * 100
    ax = breach.plot(marker="o", figsize=(9, 4.5))
    ax.set_title("SLA breach rate by month and product")
    ax.set_ylabel("% of cases past SLA")
    ax.set_xlabel("Month received")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_FOLDER, "breach_rate_by_month.png"), dpi=120)
    plt.close()

    # Bar chart to compare groups
    errors = tables["By team"]["error_rate"].drop("Unassigned", errors="ignore") * 100
    ax = errors.plot(kind="bar", figsize=(7, 4), color="steelblue")
    ax.set_title("Error rate by team")
    ax.set_ylabel("% of cases with an error")
    ax.set_xlabel("")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_FOLDER, "error_rate_by_team.png"), dpi=120)
    plt.close()


# ---------- 8. Save ----------
#now that the df has been cleaned we can save it to our outputs 
def save_outputs(df, tables):
    df.to_csv(os.path.join(OUTPUT_FOLDER, "loan_cases_clean.csv"), index=False)
    with pd.ExcelWriter(os.path.join(OUTPUT_FOLDER, "summary.xlsx")) as xl:
        for sheet_name, table in tables.items():      # loop over a dictionary
            table.to_excel(xl, sheet_name=sheet_name[:31])


def main():
    #creates output folder if it doesn't exist
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    #load the data and asign it to the variables cases and officers
    cases, officers = load_data()
    inspect(cases)

    #clean the data, add team by merging it with key value
    # and new columns
    df = clean(cases)
    df = add_team(df, officers)
    df = add_columns(df)

    #summarise the data and print the first 10 rows of each table
    tables = summarise(df)
    for name, table in tables.items():
        print(f"=== {name} ===")
        print(table.head(10))
        print()

    make_charts(tables)
    save_outputs(df, tables)
    print(f"Done. Outputs saved in '{OUTPUT_FOLDER}/'")


if __name__ == "__main__":
    main()
