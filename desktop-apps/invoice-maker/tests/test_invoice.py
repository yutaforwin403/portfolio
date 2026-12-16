import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from invoice import Invoice, next_number, render_pdf  # noqa: E402


def make():
    inv = Invoice("INV-2026-001", "Me", "Client Ltd", issue_date=date(2026, 12, 1))
    inv.add_item("Website testing", 5, 12)      # 60
    inv.add_item("Bug report", "2", "7,5")      # 15
    return inv


def test_totals():
    inv = make()
    inv.tax_rate, inv.discount = 20, 5
    assert inv.subtotal == 75
    assert inv.tax == 14          # (75 - 5) * 20%
    assert inv.total == 84
    assert inv.due_date == date(2026, 12, 15)


def test_bad_items():
    inv = make()
    for args in [("", 1, 1), ("x", 0, 1), ("x", 1, -2), ("x", "a", 1)]:
        with pytest.raises(ValueError):
            inv.add_item(*args)


def test_next_number():
    assert next_number(None, 2026) == "INV-2026-001"
    assert next_number("INV-2026-009", 2026) == "INV-2026-010"
    assert next_number("INV-2025-044", 2026) == "INV-2026-001"


def test_pdf(tmp_path):
    out = render_pdf(make(), tmp_path / "i.pdf")
    assert out.read_bytes()[:4] == b"%PDF"
    with pytest.raises(ValueError):
        render_pdf(Invoice("X", "a", "b"), tmp_path / "empty.pdf")
