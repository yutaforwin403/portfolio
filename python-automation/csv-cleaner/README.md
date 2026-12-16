# Excel/CSV Data Cleaner (Python)

A small command-line tool that turns a messy contact list into a clean, ready-to-use Excel file and flags every row that needs a human check.

## What it does

| Problem in the raw file | What the tool does |
| --- | --- |
| Extra spaces, `jOHN   smith` | Trims spaces, fixes capitalization → `John Smith` |
| Mixed-case emails | Lowercases → `john.smith@example.com` |
| Phones like `(555) 123-4567`, `0090 532 111 22 33` | Keeps digits, normalizes country prefix → `5551234567`, `+905321112233` |
| Dates like `15.02.2026`, `Feb 20 2026`, `2026/03/05` | Converts to one format → `2026-02-15` |
| Different header names (`E-mail`, `Full Name`, `Phone Number`) | Maps them to standard names |
| Empty rows | Removes them |
| Duplicate customers (same email) | Keeps the first one, removes the rest |
| Invalid / missing emails, unreadable dates | Lists them on a separate **Issues** sheet with the row number |

## Example

Input: [`sample_data/messy_customers.csv`](sample_data/messy_customers.csv) (10 rows)
Output: [`sample_data/messy_customers_cleaned.xlsx`](sample_data/messy_customers_cleaned.xlsx)

```
Done!
  Rows in:             10
  Empty rows removed:  1
  Duplicates removed:  2
  Rows out:            7
  Issues to review:    4 (see 'Issues' sheet)
```

## How to run

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python cleaner.py sample_data/messy_customers.csv
python cleaner.py my_list.xlsx -o result.xlsx
python cleaner.py my_list.csv --us-dates   # read 03/01/2026 as March 1
```

## Tests

```bash
python -m pytest
```

## Customization

Column names, cleaning rules, and output format can be adapted to any spreadsheet (product lists, orders, inventory, CRM exports, etc.).

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
