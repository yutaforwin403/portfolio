# PDF Toolkit – Desktop App (Python)

A private, offline alternative to online PDF websites: merge, extract, split and rotate PDFs on your own computer. Files are never uploaded anywhere.

![Screenshot](screenshot.png)

## Features
- **Merge** any number of PDFs, in the order you choose (move up / down)
- **Extract pages** with simple ranges: `1-3,5,8-`
- **Split** a document into one PDF per page (`report_page-01.pdf` …)
- **Rotate** all pages by 90°
- Shows page count for every file; clear error messages for wrong ranges
- Activity log with timestamps

## Tech
Python · CustomTkinter (custom dark theme in `theme.py`) · pypdf · pytest. Includes an activity log so users see every action. PDF logic lives in `pdf_tools.py` and is tested separately from the window (`app.py`).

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
Compress, add watermark / page numbers, password-protect, convert images to PDF, drag-and-drop, Windows `.exe` build.

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
