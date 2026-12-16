import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cleaner import clean_dataframe, clean_date, clean_email, clean_name, clean_phone  # noqa: E402


def test_clean_name():
    assert clean_name("  john   SMITH ") == "John Smith"


def test_clean_email():
    assert clean_email(" John.Smith@Example.com ") == "john.smith@example.com"


def test_clean_phone():
    assert clean_phone("(555) 123-4567") == "5551234567"
    assert clean_phone("+1 555 987 6543") == "+15559876543"
    assert clean_phone("0090 532 111 22 33") == "+905321112233"


def test_clean_date():
    assert clean_date("15.02.2026") == "2026-02-15"
    assert clean_date("2026/03/05") == "2026-03-05"
    assert clean_date("not a date") == ""
    assert clean_date("03/01/2026") == "2026-01-03"
    assert clean_date("03/01/2026", month_first=True) == "2026-03-01"


def test_duplicates_and_issues():
    df = pd.read_csv(Path(__file__).parent.parent / "sample_data" / "messy_customers.csv",
                     dtype=str, keep_default_na=False)
    clean, issues, stats = clean_dataframe(df)
    assert stats["empty_rows_removed"] == 1
    assert stats["duplicates_removed"] == 2
    assert clean["email"].is_unique
    problems = set(issues["problem"])
    assert {"Invalid email format", "Missing email", "Unreadable date"} <= problems
