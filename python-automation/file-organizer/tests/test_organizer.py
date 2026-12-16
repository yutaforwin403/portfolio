import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from organizer import LOG_NAME, apply_moves, clean_stem, main, plan_moves, undo  # noqa: E402


def make_files(folder: Path, names):
    for n in names:
        (folder / n).write_text("x")


def test_clean_stem():
    assert clean_stem("My  Photo (1)!!") == "my-photo-1"
    assert clean_stem("___") == "file"


def test_preview_changes_nothing(tmp_path):
    make_files(tmp_path, ["a.jpg", "b.pdf"])
    main([str(tmp_path)])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.jpg", "b.pdf"]


def test_sort_and_undo(tmp_path):
    make_files(tmp_path, ["photo.PNG", "cv.docx", "data.csv", "weird.xyz"])
    moves = plan_moves(tmp_path)
    apply_moves(moves, tmp_path / LOG_NAME)
    assert (tmp_path / "Images" / "photo.PNG").exists()
    assert (tmp_path / "Documents" / "cv.docx").exists()
    assert (tmp_path / "Spreadsheets" / "data.csv").exists()
    assert (tmp_path / "Other" / "weird.xyz").exists()

    assert undo(tmp_path / LOG_NAME) == 4
    assert sorted(p.name for p in tmp_path.iterdir()) == ["cv.docx", "data.csv", "photo.PNG", "weird.xyz"]


def test_name_collisions(tmp_path):
    make_files(tmp_path, ["Report (1).pdf", "report-1.PDF"])
    moves = plan_moves(tmp_path, rename=True)
    names = sorted(d.name for _, d in moves)
    assert len(set(names)) == 2
    assert {n.split("_", 1)[1] for n in names} == {"report-1.pdf", "report-1-2.pdf"}
