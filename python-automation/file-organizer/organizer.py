"""
File Organizer & Bulk Renamer
-----------------------------
Cleans up a messy folder (like Downloads):
  * sorts files into sub-folders by type (Images, Documents, ...)
  * optionally renames them with a date prefix and clean names
  * DRY-RUN by default: shows what would happen, changes nothing
  * writes an undo log so every move can be reversed

Usage:
    python organizer.py "C:/Users/me/Downloads"            # preview only
    python organizer.py "C:/Users/me/Downloads" --apply    # really do it
    python organizer.py "C:/Users/me/Downloads" --apply --rename
    python organizer.py --undo "C:/Users/me/Downloads/organizer_log.csv"
"""

import argparse
import csv
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".md"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp", ".key"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".ogg"},
    "Video": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".php"},
    "Installers": {".exe", ".msi", ".dmg", ".apk"},
}
LOG_NAME = "organizer_log.csv"


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return "Other"


def clean_stem(stem: str) -> str:
    """'My  Photo (1)!!' -> 'my-photo-1'"""
    stem = stem.lower()
    stem = re.sub(r"[^a-z0-9]+", "-", stem)
    return stem.strip("-") or "file"


def unique_target(target: Path, taken: set) -> Path:
    """Add -2, -3 ... if a file with the same name already exists."""
    candidate, n = target, 2
    while candidate.exists() or candidate in taken:
        candidate = target.with_name(f"{target.stem}-{n}{target.suffix}")
        n += 1
    return candidate


def plan_moves(folder: Path, rename: bool = False):
    """Return a list of (source, destination) pairs without touching anything."""
    moves, taken = [], set()
    for f in sorted(folder.iterdir()):
        if not f.is_file() or f.name == LOG_NAME or f.name.startswith("."):
            continue
        dest_dir = folder / category_for(f)
        name = f.name
        if rename:
            modified = datetime.fromtimestamp(f.stat().st_mtime)
            name = f"{modified:%Y-%m-%d}_{clean_stem(f.stem)}{f.suffix.lower()}"
        dest = unique_target(dest_dir / name, taken)
        taken.add(dest)
        moves.append((f, dest))
    return moves


def apply_moves(moves, log_path: Path) -> None:
    with open(log_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["original", "moved_to"])
        for src, dest in moves:
            dest.parent.mkdir(exist_ok=True)
            shutil.move(str(src), str(dest))
            writer.writerow([str(src), str(dest)])


def undo(log_path: Path) -> int:
    with open(log_path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    restored = 0
    for row in reversed(rows):
        src, dest = Path(row["moved_to"]), Path(row["original"])
        if src.exists() and not dest.exists():
            shutil.move(str(src), str(dest))
            restored += 1
    # remove category folders that are now empty
    for d in {Path(r["moved_to"]).parent for r in rows}:
        if d.exists() and not any(d.iterdir()):
            d.rmdir()
    log_path.unlink()
    return restored


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sort and rename files in a folder.")
    ap.add_argument("folder", nargs="?", type=Path)
    ap.add_argument("--apply", action="store_true", help="Actually move files (default: preview)")
    ap.add_argument("--rename", action="store_true", help="Rename to YYYY-MM-DD_clean-name.ext")
    ap.add_argument("--undo", type=Path, metavar="LOG", help="Reverse a previous run using its log")
    args = ap.parse_args(argv)

    if args.undo:
        print(f"Restored {undo(args.undo)} files.")
        return 0
    if not args.folder or not args.folder.is_dir():
        print("Please give an existing folder.")
        return 1

    moves = plan_moves(args.folder, args.rename)
    if not moves:
        print("Nothing to organize.")
        return 0

    counts = {}
    for src, dest in moves:
        counts[dest.parent.name] = counts.get(dest.parent.name, 0) + 1
        print(f"{src.name:40} -> {dest.parent.name}/{dest.name}")
    print("\nSummary: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))

    if args.apply:
        log = args.folder / LOG_NAME
        apply_moves(moves, log)
        print(f"\nDone. {len(moves)} files moved. Undo with: python organizer.py --undo \"{log}\"")
    else:
        print("\nPreview only. Nothing was changed. Add --apply to do it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
