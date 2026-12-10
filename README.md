# Loan Operations Analysis (Python)

A small data analysis project on a **synthetic** consumer-loan processing queue (July to November 2026).
It cleans a messy export, measures how the queue is performing, and turns the results into tables, charts and findings.

> **Data notice:** all data in this repository is synthetic, generated for practice.
> It contains no real bank, customer or employee information. Real bank data is confidential and is never used here.

## Questions answered

- How many cases come in each month, and are there spikes?
- How long do cases take (turnaround time), by product?
- Which products and months have the most SLA breaches?
- Which teams have the highest error and rework rates?
- How big is the backlog of open cases, and how many are already past SLA?
- Which cases are outliers (unusually slow)?

## Project structure

```
loan-ops-analysis/
├── data/
│   ├── loan_cases.csv        # ~3,900 synthetic loan cases (deliberately messy)
│   └── officers.xlsx         # officer -> team lookup
├── loan_analysis.ipynb       # step-by-step analysis in Jupyter
├── loan_analysis.py          # the same analysis as a rerunnable script
├── adapted_script/
│   ├── weekly_sla_report_original.py   # a script received from someone else (has a bug)
│   └── weekly_sla_report_adapted.py    # fixed and adapted version
├── output/                   # charts, cleaned data and Excel summary (created when run)
└── requirements.txt
```

## How to run

```
pip install -r requirements.txt
python loan_analysis.py
```

Or open `loan_analysis.ipynb` in Jupyter Notebook or VS Code and run all cells.
Run commands from the project's main folder so the `data/` paths work.

## What the analysis does

| Step | What happens | Tools |
|---|---|---|
| Load | Read the cases CSV and the officers Excel file | `pd.read_csv`, `pd.read_excel` |
| Inspect | Count rows, duplicates and blanks | `shape`, `duplicated`, `isna` |
| Clean | Remove duplicates, tidy text, fix numbers stored as text, read two date formats, fill blanks | `drop_duplicates`, `str.strip`, `to_numeric`, `to_datetime`, `fillna` |
| Merge | Add each officer's team to their cases | `merge` |
| New columns | Turnaround days, age of open cases, SLA breach, error flag, month | date subtraction, `.dt.days` |
| Summarise | Volume, mean / median / 90th percentile turnaround, breach and error rates by month, product and team; backlog; outliers | `groupby`, `agg`, `pivot_table`, `quantile`, filtering |
| Charts | Line chart for breach-rate trend, bar chart to compare teams | matplotlib |
| Save | Cleaned CSV and a multi-sheet Excel summary | `to_csv`, `ExcelWriter` |

## Charts

![SLA breach rate by month and product](output/breach_rate_by_month.png)

![Error rate by team](output/error_rate_by_team.png)

## Findings

*To be written: 3 to 5 findings, each with a number and a suggested next step.*

1.
2.
3.

## Adapting someone else's script

`adapted_script/weekly_sla_report_original.py` is a script inherited from a former colleague. It crashed with
`KeyError: 'recieved_date'`. The adapted version:

1. fixes the column-name typo (`recieved_date` → `received_date`),
2. moves the report date and a product filter into settings at the top,
3. creates the output folder if it is missing.

## Skills practised

Python basics (variables, lists, dictionaries, loops, functions) · reading and writing CSV and Excel ·
pandas (inspect, clean, filter, group by, merge, new columns) · summary statistics · matplotlib charts ·
Jupyter notebooks and `.py` scripts · reading and adapting an existing script.
