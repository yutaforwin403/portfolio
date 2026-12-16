import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from storage import ExpenseStore  # noqa: E402


@pytest.fixture
def store(tmp_path):
    return ExpenseStore(tmp_path / "t.db")


def test_add_and_list(store):
    store.add("12,50", "Food", "Lunch", "2026-12-01")
    store.add(30, "Bills", "Internet", "2026-12-03")
    rows = store.list("2026-12")
    assert len(rows) == 2
    assert rows[0][1] == "2026-12-03"  # newest first
    assert rows[1][4] == 12.5           # comma decimal accepted


def test_totals_by_month(store):
    store.add(10, "Food", day="2026-11-30")
    store.add(5, "Food", day="2026-12-01")
    store.add(20, "Fun", day="2026-12-02")
    assert store.totals_by_category("2026-12") == {"Fun": 20, "Food": 5}


@pytest.mark.parametrize("amount,cat,day", [("abc", "Food", None), (-3, "Food", None),
                                            (5, "Nope", None), (5, "Food", "12/01/2026")])
def test_bad_input(store, amount, cat, day):
    with pytest.raises(ValueError):
        store.add(amount, cat, day=day)


def test_delete_and_export(store, tmp_path):
    a = store.add(1, "Other", day="2026-12-01")
    store.add(2, "Other", day="2026-12-02")
    store.delete(a)
    out = tmp_path / "e.csv"
    assert store.export_csv(out) == 1
    assert "2.00" in out.read_text(encoding="utf-8-sig")
