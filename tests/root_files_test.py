"""בדיקה שבתיקייה הראשית יש רק קבצים ותיקיות שמופיעים בטבלה ב-README.md."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE_HEADING = "## מבנה הפרויקט"


def allowed_root_names(readme_text: str) -> set[str]:
    """השמות שמותרים בתיקייה הראשית, לפי העמודה הראשונה בטבלה."""
    if TABLE_HEADING not in readme_text:
        raise AssertionError(f"לא נמצא הפרק '{TABLE_HEADING}' ב-README.md")
    section = readme_text.split(TABLE_HEADING, 1)[1]
    names = set()
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        first_cell = line.split("|")[1]
        match = re.search(r"`([^`]+)`", first_cell)
        if match:
            names.add(match.group(1).strip("/").split("/")[0])
    if not names:
        raise AssertionError("לא נמצאו שמות בטבלה 'מבנה הפרויקט' ב-README.md")
    return names


def root_entries(repo: Path) -> set[str]:
    """הקבצים והתיקיות בתיקייה הראשית ש-git רואה, כולל חדשים, בלי מה ש-git מתעלם ממנו."""
    output = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return {line.split("/")[0] for line in output.splitlines() if line}


def unknown_root_entries(repo: Path) -> set[str]:
    readme = (repo / "README.md").read_text(encoding="utf-8")
    return root_entries(repo) - allowed_root_names(readme)


def test_repo_root_has_only_listed_entries():
    unknown = unknown_root_entries(ROOT)
    assert not unknown, (
        "בתיקייה הראשית יש קבצים או תיקיות שלא בטבלה ב-README.md: "
        + ", ".join(sorted(unknown))
    )


def _make_repo(tmp_path: Path, readme_rows: list[str]) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    table = "\n".join(f"| `{row}` | הסבר |" for row in readme_rows)
    (tmp_path / "README.md").write_text(
        f"# test\n\n{TABLE_HEADING}\n\n| קובץ | מה יש בו |\n|---|---|\n{table}\n",
        encoding="utf-8",
    )
    return tmp_path


def test_all_entries_in_table_pass(tmp_path):
    repo = _make_repo(tmp_path, ["README.md", "docs/product.md"])
    (repo / "docs").mkdir()
    (repo / "docs" / "product.md").write_text("x", encoding="utf-8")
    assert unknown_root_entries(repo) == set()


def test_new_file_not_in_table_fails_with_its_name(tmp_path):
    repo = _make_repo(tmp_path, ["README.md"])
    (repo / "notes.txt").write_text("x", encoding="utf-8")
    assert unknown_root_entries(repo) == {"notes.txt"}


def test_ignored_entries_are_skipped(tmp_path):
    repo = _make_repo(tmp_path, ["README.md", ".gitignore"])
    (repo / ".gitignore").write_text(".venv/\n", encoding="utf-8")
    (repo / ".venv").mkdir()
    (repo / ".venv" / "file.txt").write_text("x", encoding="utf-8")
    assert unknown_root_entries(repo) == set()
