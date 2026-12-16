# Invoice Maker – Desktop App (Python)

A small desktop app for freelancers and small businesses: fill in your details, add items, and save a clean PDF invoice in seconds.

| App | Generated PDF |
| --- | --- |
| ![App](screenshot.png) | [sample_invoice.pdf](sample_invoice.pdf) |

## Features
- Seller, client, line items (quantity × price), tax %, discount, currency symbol, notes
- Live preview with subtotal, tax and total
- **Automatic invoice numbers** (`INV-2026-001`, `INV-2026-002` … restarts each year)
- Remembers your business details for the next invoice
- Professional A4 PDF with due date (issue date + 14 days)
- Input validation (empty items, negative prices, wrong numbers)

## Tech
Python · CustomTkinter (custom dark theme in `theme.py`) · ReportLab · pytest. Calculations and PDF output (`invoice.py`) are tested separately from the window (`app.py`).

## How to run

```bash
pip install -r requirements.txt
python app.py
```

## Tests

```bash
python -m pytest
```

## Possible extensions
Logo upload, client list, invoice history, email sending, multiple languages/currencies, Windows `.exe`.

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
