"""PDF operations used by the PDF Toolkit app (no window code here, so it is easy to test)."""

from pathlib import Path

from pypdf import PdfReader, PdfWriter


def parse_ranges(text: str, page_count: int) -> list[int]:
    """'1-3, 5, 8-' -> [0, 1, 2, 4, 7, 8, ...] (zero-based page indexes)."""
    pages = []
    for part in text.replace(" ", "").split(","):
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            start = int(start) if start else 1
            end = int(end) if end else page_count
        else:
            start = end = int(part)
        if not (1 <= start <= end <= page_count):
            raise ValueError(f"Page range '{part}' is outside 1-{page_count}")
        pages.extend(range(start - 1, end))
    if not pages:
        raise ValueError("No pages selected")
    return pages


def page_count(path: str | Path) -> int:
    return len(PdfReader(str(path)).pages)


def merge(files: list[str | Path], output: str | Path) -> int:
    """Merge PDFs in the given order. Returns total page count."""
    if len(files) < 2:
        raise ValueError("Select at least two PDF files to merge")
    writer = PdfWriter()
    for f in files:
        for page in PdfReader(str(f)).pages:
            writer.add_page(page)
    with open(output, "wb") as fh:
        writer.write(fh)
    return len(writer.pages)


def extract(file: str | Path, ranges: str, output: str | Path) -> int:
    """Save only the selected pages (e.g. '1-3,5') to a new PDF."""
    reader = PdfReader(str(file))
    writer = PdfWriter()
    for i in parse_ranges(ranges, len(reader.pages)):
        writer.add_page(reader.pages[i])
    with open(output, "wb") as fh:
        writer.write(fh)
    return len(writer.pages)


def split_all(file: str | Path, out_dir: str | Path) -> list[Path]:
    """Save every page as its own PDF: name_page-01.pdf, name_page-02.pdf ..."""
    file, out_dir = Path(file), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(file))
    width = len(str(len(reader.pages)))
    outputs = []
    for i, page in enumerate(reader.pages, start=1):
        writer = PdfWriter()
        writer.add_page(page)
        out = out_dir / f"{file.stem}_page-{i:0{max(2, width)}d}.pdf"
        with open(out, "wb") as fh:
            writer.write(fh)
        outputs.append(out)
    return outputs


def rotate(file: str | Path, degrees: int, output: str | Path) -> int:
    if degrees % 90:
        raise ValueError("Rotation must be a multiple of 90")
    writer = PdfWriter()
    for page in PdfReader(str(file)).pages:
        writer.add_page(page.rotate(degrees))
    with open(output, "wb") as fh:
        writer.write(fh)
    return len(writer.pages)
