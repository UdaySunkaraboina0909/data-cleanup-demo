"""Clean a messy customer CSV into a tidy Excel file, and say exactly what changed.

Usage: python clean.py messy_customers.csv            # writes messy_customers_clean.xlsx

Rules applied:
  - names: trimmed, single spaces, Title Case
  - emails: trimmed, lower case, spaces removed; invalid ones flagged, never guessed
  - phones: reduced to the 10-digit Indian mobile number; anything else flagged
  - cities: trimmed and Title Case, so "hyderabad " and "HYDERABAD" become one value
  - dates: four input formats read as day-first and written as YYYY-MM-DD
  - amounts: "Rs. 1,234.50" becomes the number 1234.5
  - empty rows dropped; duplicates (same email and phone) dropped, first one kept
Rows with a problem are kept and listed on the "Needs review" sheet. Nothing is silently deleted
except empty rows and duplicates, and both are counted on the "Summary" sheet.
"""
from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

COLUMNS = ["name", "email", "phone", "city", "order_date", "amount"]
DATE_FORMATS = ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"]
EMAIL = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")


def clean_name(v: str) -> str:
    return re.sub(r"\s+", " ", v).strip().title()


def clean_email(v: str) -> str:
    return re.sub(r"\s+", "", v).lower()


def clean_phone(v: str) -> str:
    digits = re.sub(r"\D", "", v)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits


def clean_date(v: str) -> str:
    v = v.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(v, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ""


def clean_amount(v: str):
    digits = re.sub(r"[^\d.]", "", v.replace("Rs.", ""))
    return float(digits) if digits else None


def clean(df: pd.DataFrame):
    df = df.fillna("").astype(str)
    df.columns = COLUMNS
    start = len(df)
    df = df[df.apply(lambda r: any(c.strip() for c in r), axis=1)].copy()
    empty = start - len(df)

    df["name"] = df["name"].map(clean_name)
    df["email"] = df["email"].map(clean_email)
    df["phone"] = df["phone"].map(clean_phone)
    df["city"] = df["city"].map(lambda v: v.strip().title())
    df["order_date"] = df["order_date"].map(clean_date)
    df["amount"] = df["amount"].map(clean_amount)

    before = len(df)
    df = df.drop_duplicates(subset=["email", "phone"], keep="first").copy()
    duplicates = before - len(df)

    problems = []
    for _, r in df.iterrows():
        issue = []
        if not EMAIL.match(r["email"]):
            issue.append("invalid email")
        if len(r["phone"]) != 10:
            issue.append("phone is not 10 digits")
        if not r["order_date"]:
            issue.append("unreadable date")
        problems.append(", ".join(issue))
    df["issue"] = problems
    review = df[df["issue"] != ""]
    summary = {
        "Rows in": start, "Empty rows dropped": empty, "Duplicates dropped": duplicates,
        "Rows out": len(df), "Rows needing review": len(review),
        "Distinct cities": df["city"].nunique(), "Total amount": round(float(df["amount"].sum()), 2),
    }
    return df, review, summary


def main(path: str) -> None:
    src = Path(path)
    df, review, summary = clean(pd.read_csv(src, dtype=str, keep_default_na=False))
    out = src.with_name(src.stem + "_clean.xlsx")
    with pd.ExcelWriter(out) as xl:
        df.drop(columns="issue").to_excel(xl, sheet_name="Clean", index=False)
        review.to_excel(xl, sheet_name="Needs review", index=False)
        pd.DataFrame(list(summary.items()), columns=["Measure", "Value"]).to_excel(
            xl, sheet_name="Summary", index=False)
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("->", out.name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "messy_customers.csv")
