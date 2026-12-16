# File Organizer & Bulk Renamer (Python)

Cleans up a messy folder (Downloads, Desktop, a shared drive) in seconds: files are sorted into folders by type and can be renamed to a clean, date-prefixed format. **Safe by design:** it only previews by default, and every real run writes an undo log.

## Features
- Sorts files into `Images`, `Documents`, `Spreadsheets`, `Presentations`, `Audio`, `Video`, `Archives`, `Code`, `Installers`, `Other`
- Optional renaming: `CV - Final FINAL.docx` → `2026-12-16_cv-final-final.docx`
- Never overwrites: duplicate names get `-2`, `-3` …
- **Dry-run by default**: nothing changes until you add `--apply`
- **One-command undo** using the log file
- No extra libraries needed (standard Python only)

## Example (preview)

```
$ python organizer.py ~/Downloads --rename
CV - Final FINAL.docx      -> Documents/2026-12-16_cv-final-final.docx
Holiday Photo (1).png      -> Images/2026-12-16_holiday-photo-1.png
IMG_2041.JPG               -> Images/2026-12-16_img-2041.jpg
budget 2026.xlsx           -> Spreadsheets/2026-12-16_budget-2026.xlsx
setup.exe                  -> Installers/2026-12-16_setup.exe
random.xyz                 -> Other/2026-12-16_random.xyz

Summary: Documents: 1, Images: 2, Installers: 1, Other: 1, Spreadsheets: 1
Preview only. Nothing was changed. Add --apply to do it.
```

## How to run

```bash
python organizer.py "C:/Users/me/Downloads"                 # preview
python organizer.py "C:/Users/me/Downloads" --apply         # sort
python organizer.py "C:/Users/me/Downloads" --apply --rename
python organizer.py --undo "C:/Users/me/Downloads/organizer_log.csv"
```

## Tests

```bash
pip install -r requirements.txt
python -m pytest
```

## Customization
Custom categories, renaming by client/project/invoice number, scheduled daily runs, or sorting into cloud folders (Google Drive / Dropbox) on request.

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
