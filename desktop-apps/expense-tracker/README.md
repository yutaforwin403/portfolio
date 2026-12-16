# Expense Tracker – Desktop App (Python)

A simple, modern-looking desktop app to record daily expenses, see monthly totals per category, and export to CSV/Excel. Runs on Windows, macOS and Linux.

![Screenshot](screenshot.png)

## Features
- Add expenses with amount, category, description and date (accepts `12,50` or `12.50`)
- Dashboard cards: monthly total, entries, top category, average
- Monthly view with **totals by category** and colored progress bars
- Delete entries with one click
- **Export to CSV** (opens in Excel)
- Data stored locally in a SQLite database — no internet or account needed
- Input validation with friendly error messages

## Tech
Python · CustomTkinter (custom dark theme in `theme.py`) · SQLite · pytest

The data layer (`storage.py`) is separate from the window code (`app.py`), so the logic is fully tested without opening a window.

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
Budgets with alerts, charts, multiple users, receipt photos, a single `.exe` file for Windows (PyInstaller).

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
