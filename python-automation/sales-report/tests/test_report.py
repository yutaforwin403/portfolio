import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from report import build_pdf, load_sales, summarize  # noqa: E402


def sample(tmp_path):
    f = tmp_path / "s.csv"
    pd.DataFrame({
        "Date": ["2026-01-05", "2026-01-20", "2026-02-03"],
        "Product": ["A", "B", "A"],
        "Region": ["North", "South", "North"],
        "Quantity": [2, 1, 3],
        "Unit Price": [10, 50, 10],
    }).to_csv(f, index=False)
    return f


def test_summary_numbers(tmp_path):
    s = summarize(load_sales(sample(tmp_path)))
    assert s["total_revenue"] == 100
    assert s["total_units"] == 6
    assert s["by_region"]["North"] == 50
    assert list(s["top_products"].index) == ["A", "B"] or s["top_products"].loc["A", "revenue"] == 50


def test_pdf_created(tmp_path):
    out = tmp_path / "r.pdf"
    build_pdf(summarize(load_sales(sample(tmp_path))), out, "Test")
    assert out.exists() and out.read_bytes()[:4] == b"%PDF"


def test_missing_column(tmp_path):
    f = tmp_path / "bad.csv"
    pd.DataFrame({"Date": ["2026-01-01"]}).to_csv(f, index=False)
    try:
        load_sales(f)
    except ValueError as e:
        assert "product" in str(e)
    else:
        raise AssertionError("expected ValueError")
