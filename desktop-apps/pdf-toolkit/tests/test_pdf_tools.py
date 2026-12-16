import sys
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pdf_tools  # noqa: E402


def blank_pdf(path, pages):
    w = PdfWriter()
    for _ in range(pages):
        w.add_blank_page(width=200, height=300)
    with open(path, "wb") as fh:
        w.write(fh)
    return path


def test_parse_ranges():
    assert pdf_tools.parse_ranges("1-3, 5", 10) == [0, 1, 2, 4]
    assert pdf_tools.parse_ranges("8-", 10) == [7, 8, 9]
    with pytest.raises(ValueError):
        pdf_tools.parse_ranges("4-12", 10)
    with pytest.raises(ValueError):
        pdf_tools.parse_ranges("", 10)


def test_merge(tmp_path):
    a, b = blank_pdf(tmp_path / "a.pdf", 2), blank_pdf(tmp_path / "b.pdf", 3)
    assert pdf_tools.merge([a, b], tmp_path / "m.pdf") == 5
    with pytest.raises(ValueError):
        pdf_tools.merge([a], tmp_path / "x.pdf")


def test_extract_and_split(tmp_path):
    src = blank_pdf(tmp_path / "doc.pdf", 6)
    assert pdf_tools.extract(src, "2-4", tmp_path / "e.pdf") == 3
    files = pdf_tools.split_all(src, tmp_path / "out")
    assert [f.name for f in files][:2] == ["doc_page-01.pdf", "doc_page-02.pdf"]
    assert len(files) == 6


def test_rotate(tmp_path):
    src = blank_pdf(tmp_path / "r.pdf", 1)
    pdf_tools.rotate(src, 90, tmp_path / "rot.pdf")
    assert PdfReader(str(tmp_path / "rot.pdf")).pages[0].rotation == 90
    with pytest.raises(ValueError):
        pdf_tools.rotate(src, 45, tmp_path / "bad.pdf")
