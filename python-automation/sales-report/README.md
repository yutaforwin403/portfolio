# Excel → PDF Sales Report Generator (Python)

Turns a raw sales spreadsheet into a clean, shareable PDF report in one command — no manual copy-pasting into Word or PowerPoint.

## What's in the report
- **KPI row:** total revenue, units sold, number of orders, average order value
- **Monthly revenue chart**
- **Top 5 products** by revenue
- **Revenue by region** with percentage share

## Example

Input: [`sample_data/sales_2026.xlsx`](sample_data/sales_2026.xlsx) (240 orders, Jan–Jun 2026, generated demo data)
Output: [`sample_data/sales_2026.pdf`](sample_data/sales_2026.pdf)

![Report preview](sample_data/preview.png)

## Input format

| Date | Product | Region | Quantity | Unit Price |
| --- | --- | --- | --- | --- |
| 2026-01-05 | Wireless Mouse | North | 2 | 24.99 |

Header names are case-insensitive. Works with `.xlsx` and `.csv`.

## How to run

```bash
pip install -r requirements.txt
python report.py sample_data/sales_2026.xlsx --title "Sales Report – H1 2026"
python report.py my_sales.csv -o report.pdf
```

## Tests

```bash
python -m pytest
```

## Customization
Logo, colors, extra sections (per-salesperson, per-customer), weekly/monthly scheduling, or emailing the PDF automatically can be added on request.

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
