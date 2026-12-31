import pandas as pd

import clean
import make_messy


def test_field_rules():
    assert clean.clean_name("  asha   RAO ") == "Asha Rao"
    assert clean.clean_email(" Asha.Rao1 @ EXAMPLE.com ") == "asha.rao1@example.com"
    assert clean.clean_phone("+91 9123456789") == "9123456789"
    assert clean.clean_phone("09123456789") == "9123456789"
    assert clean.clean_phone("91-9123456789") == "9123456789"
    assert clean.clean_date("05/03/2026") == "2026-03-05"
    assert clean.clean_date("2026-03-05") == "2026-03-05"
    assert clean.clean_date("5-3-2026") == "2026-03-05"
    assert clean.clean_date("not a date") == ""
    assert clean.clean_amount("Rs. 1,234.50") == 1234.5


def test_whole_file():
    header = ["Customer Name", "E-mail", "Phone No", "City", "Order Date", "Amount"]
    raw = make_messy.build()
    df, review, summary = clean.clean(pd.DataFrame(raw, columns=header))
    assert summary["Rows in"] == 335 and summary["Empty rows dropped"] == 5
    assert summary["Rows out"] + summary["Duplicates dropped"] + 5 == 335
    assert summary["Duplicates dropped"] >= 30
    assert not df.duplicated(subset=["email", "phone"]).any()
    assert set(df["city"]) == {"Hyderabad", "Mumbai", "Pune", "Delhi", "New Delhi"}
    assert (df["order_date"].str.len() == 10).all()
    assert df["amount"].between(200, 90000).all()
    ok = df[df["issue"] == ""]
    assert ok["email"].str.match(clean.EMAIL).all() and (ok["phone"].str.len() == 10).all()
    assert len(review) == summary["Rows needing review"] > 0
