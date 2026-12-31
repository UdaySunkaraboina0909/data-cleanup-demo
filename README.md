# data-cleanup-demo

A Python script that turns a messy customer CSV into a clean Excel file and reports exactly what it changed.

Personal demo project. The sample file is generated; every name, email and phone number in it is made up.

## What it fixes

| Problem in the file | Result |
|---|---|
| `  asha   RAO ` | `Asha Rao` |
| ` Asha.Rao1 @ EXAMPLE.com ` | `asha.rao1@example.com` |
| `+91 9123456789`, `09123456789`, `91-9123456789` | `9123456789` |
| `hyderabad `, `HYDERABAD` | `Hyderabad` |
| `05/03/2026`, `5-3-2026`, `05.03.2026`, `2026-03-05` | `2026-03-05` |
| `Rs. 1,234.50` | the number `1234.5` |
| empty rows, repeated customers | removed and counted |

Rows it cannot fix safely (an email with no `@`, a phone number with missing digits) are kept and listed on a **Needs review** sheet. Nothing is guessed.

## Try it

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python clean.py messy_customers.csv
```

Output for the included sample:

```
Rows in: 335
Empty rows dropped: 5
Duplicates dropped: 30
Rows out: 300
Rows needing review: 23
Distinct cities: 5
```

The result, `messy_customers_clean.xlsx`, is in this repository with three sheets: Clean, Needs review, Summary.

## Tests

```bash
.venv/bin/python -m pytest -q
```

Two tests: each field rule, and the whole file (row counts add up, no duplicates remain, every date and city is normalised).
