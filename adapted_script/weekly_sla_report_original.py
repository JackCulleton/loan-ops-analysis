# weekly SLA report - written by a former colleague
# run every Monday to see which products are breaching SLA
# NOTE: this version crashes with KeyError: 'recieved_date'

import pandas as pd

df = pd.read_csv("data/loan_cases.csv")
df = df.drop_duplicates()
df["product"] = df["product"].str.strip().str.title()

# dates come in two formats
d1 = pd.to_datetime(df["recieved_date"], format="%Y-%m-%d", errors="coerce")
d2 = pd.to_datetime(df["recieved_date"], format="%d/%m/%Y", errors="coerce")
df["recieved_date"] = d1.fillna(d2)
df["completed_date"] = pd.to_datetime(df["completed_date"])

# open cases are aged to the report date
df["age"] = (df["completed_date"].fillna(pd.Timestamp("2026-11-30")) - df["recieved_date"]).dt.days
df["breach"] = df["age"] > df["sla_days"]

report = df.groupby("product").agg(cases=("case_id", "count"), breaches=("breach", "sum"))
report["breach_rate"] = (report["breaches"] / report["cases"] * 100).round(1)
report = report.sort_values("breach_rate", ascending=False)

print(report)
report.to_excel("reports/weekly_sla_report.xlsx")
