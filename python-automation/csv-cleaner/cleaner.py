"""
Excel/CSV Data Cleaner
----------------------
Cleans a messy customer/contact list and saves a tidy Excel file
with a second sheet that lists every problem found.

Usage:
    python cleaner.py sample_data/messy_customers.csv
    python cleaner.py input.xlsx -o cleaned.xlsx
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")

# Common header spellings mapped to one standard name
COLUMN_ALIASES = {
    "name": "name", "full name": "name", "fullname": "name", "customer": "name",
    "email": "email", "e-mail": "email", "mail": "email", "email address": "email",
    "phone": "phone", "phone number": "phone", "mobile": "phone", "tel": "phone",
    "city": "city", "town": "city",
    "signup date": "signup_date", "signup_date": "signup_date", "date": "signup_date",
    "joined": "signup_date",
}


def load_file(path: Path) -> pd.DataFrame:
    """Read CSV or Excel into a DataFrame (everything as text)."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(path, dtype=str, keep_default_na=False)
    raise ValueError(f"Unsupported file type: {suffix} (use .csv or .xlsx)")


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Trim header names and map known aliases to standard names."""
    new_cols = []
    for col in df.columns:
        key = str(col).strip().lower()
        new_cols.append(COLUMN_ALIASES.get(key, key.replace(" ", "_")))
    df.columns = new_cols
    return df


def clean_name(value: str) -> str:
    value = " ".join(str(value).split())  # collapse extra spaces
    return value.title() if value else ""


def clean_email(value: str) -> str:
    return str(value).strip().lower()


def clean_phone(value: str) -> str:
    """Keep digits only; keep a leading + for international numbers."""
    value = str(value).strip()
    if not value:
        return ""
    plus = value.startswith("+") or value.startswith("00")
    digits = re.sub(r"\D", "", value)
    if value.startswith("00"):
        digits = digits[2:]
    return ("+" + digits) if plus else digits


def clean_date(value: str, month_first: bool = False) -> str:
    """Convert many date formats to YYYY-MM-DD. Returns '' if unreadable.

    Dates like 03/01/2026 are read as day/month (European) by default;
    pass month_first=True for US-style month/day.
    """
    value = str(value).strip()
    if not value:
        return ""
    year_first = bool(re.match(r"^\d{4}[-/.]", value))
    dayfirst = not (year_first or month_first)
    try:
        parsed = pd.to_datetime(value, dayfirst=dayfirst, errors="raise")
        return parsed.strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return ""


def clean_dataframe(df: pd.DataFrame, month_first: bool = False):
    """Clean the data. Returns (clean_df, issues_df, stats)."""
    stats = {"rows_in": len(df)}
    df = standardize_columns(df.copy())

    # Trim spaces in every cell
    df = df.apply(lambda col: col.astype(str).str.strip())

    # Drop fully empty rows
    df = df[~(df == "").all(axis=1)]
    stats["empty_rows_removed"] = stats["rows_in"] - len(df)

    if "name" in df:
        df["name"] = df["name"].map(clean_name)
    if "city" in df:
        df["city"] = df["city"].map(clean_name)
    if "email" in df:
        df["email"] = df["email"].map(clean_email)
    if "phone" in df:
        df["phone"] = df["phone"].map(clean_phone)

    issues = []
    if "signup_date" in df:
        original = df["signup_date"].copy()
        df["signup_date"] = df["signup_date"].map(lambda v: clean_date(v, month_first))
        for idx in df.index:
            if original[idx] and not df.at[idx, "signup_date"]:
                issues.append((idx, "signup_date", original[idx], "Unreadable date"))

    if "email" in df:
        for idx, email in df["email"].items():
            if not email:
                issues.append((idx, "email", "", "Missing email"))
            elif not EMAIL_RE.match(email):
                issues.append((idx, "email", email, "Invalid email format"))

    # Remove duplicates (same email, or same row if no email column)
    before = len(df)
    if "email" in df:
        has_email = df["email"] != ""
        dupes = df[has_email].duplicated(subset="email", keep="first")
        df = df.drop(dupes[dupes].index)
    else:
        df = df.drop_duplicates()
    stats["duplicates_removed"] = before - len(df)

    # Keep only issues for rows that are still in the file
    kept = set(df.index)
    issues_df = pd.DataFrame(
        [(i + 2, c, v, p) for i, c, v, p in issues if i in kept],  # +2 = Excel row number
        columns=["source_row", "column", "value", "problem"],
    )
    df = df.reset_index(drop=True)
    stats["rows_out"] = len(df)
    stats["issues_found"] = len(issues_df)
    return df, issues_df, stats


def save_excel(df: pd.DataFrame, issues: pd.DataFrame, out_path: Path) -> None:
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Cleaned", index=False)
        issues.to_excel(writer, sheet_name="Issues", index=False)
        for sheet in writer.sheets.values():
            for column in sheet.columns:
                width = max(len(str(c.value or "")) for c in column) + 2
                sheet.column_dimensions[column[0].column_letter].width = min(width, 50)
            sheet.freeze_panes = "A2"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Clean a messy CSV/Excel contact list.")
    parser.add_argument("input", type=Path, help="Path to .csv or .xlsx file")
    parser.add_argument("-o", "--output", type=Path, help="Output .xlsx path")
    parser.add_argument("--us-dates", action="store_true",
                        help="Read dates like 03/01/2026 as month/day (US style)")
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"File not found: {args.input}")
        return 1

    output = args.output or args.input.with_name(args.input.stem + "_cleaned.xlsx")
    df, issues, stats = clean_dataframe(load_file(args.input), month_first=args.us_dates)
    save_excel(df, issues, output)

    print("Done!")
    print(f"  Rows in:             {stats['rows_in']}")
    print(f"  Empty rows removed:  {stats['empty_rows_removed']}")
    print(f"  Duplicates removed:  {stats['duplicates_removed']}")
    print(f"  Rows out:            {stats['rows_out']}")
    print(f"  Issues to review:    {stats['issues_found']} (see 'Issues' sheet)")
    print(f"  Saved to:            {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
