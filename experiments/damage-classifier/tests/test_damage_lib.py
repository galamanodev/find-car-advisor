"""בדיקות לקוד העזר של מחברת האימון. מריצים במפורש:
.venv\\Scripts\\python -m pytest experiments/damage-classifier/tests -q
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))

from damage_lib import (  # noqa: E402
    binary_label,
    choose_threshold,
    evaluate,
    remove_duplicates,
    split_dataset,
)

# ---------- התוויות ----------


@pytest.mark.parametrize("folder", ["F_Normal", "R_Normal"])
def test_normal_folders_are_clean(folder):
    assert binary_label(folder) == "clean"


@pytest.mark.parametrize("folder", ["F_Crushed", "R_Crushed", "F_Breakage", "R_Breakage"])
def test_crushed_and_breakage_folders_are_damaged(folder):
    assert binary_label(folder) == "damaged"


def test_unknown_folder_stops_with_its_name():
    with pytest.raises(ValueError, match="F_Scratch"):
        binary_label("F_Scratch")


# ---------- תמונות כפולות ----------


def test_identical_files_keep_only_the_first(tmp_path):
    first = tmp_path / "a.jpg"
    copy = tmp_path / "b.jpg"
    other = tmp_path / "c.jpg"
    first.write_bytes(b"same image")
    copy.write_bytes(b"same image")
    other.write_bytes(b"another image")

    kept = remove_duplicates([first, copy, other])

    assert kept == [first, other]


def test_no_duplicates_keeps_everything_in_order(tmp_path):
    files = []
    for name in ["x.jpg", "y.jpg", "z.jpg"]:
        path = tmp_path / name
        path.write_bytes(name.encode())
        files.append(path)

    assert remove_duplicates(files) == files


# ---------- החלוקה ----------


def _items(counts):
    """פריטים מדומים: (שם קובץ, התווית המקורית)."""
    return [
        (f"{label}_{i}.jpg", label) for label, count in counts.items() for i in range(count)
    ]


def test_split_is_70_15_15_inside_every_original_label():
    items = _items({"F_Normal": 100, "R_Crushed": 40})

    parts = split_dataset(items, seed=7)

    for label, total in [("F_Normal", 100), ("R_Crushed", 40)]:
        sizes = [sum(1 for _, lab in parts[part] if lab == label) for part in parts]
        assert sizes == [round(total * 0.70), round(total * 0.15), total - round(total * 0.70) - round(total * 0.15)]


def test_split_has_train_val_and_test_without_overlap_or_loss():
    items = _items({"F_Normal": 50, "F_Breakage": 30, "R_Normal": 20})

    parts = split_dataset(items, seed=7)

    assert list(parts) == ["train", "val", "test"]
    all_names = [name for part in parts.values() for name, _ in part]
    assert sorted(all_names) == sorted(name for name, _ in items)
    assert len(set(all_names)) == len(all_names)


def test_same_seed_gives_the_same_split():
    items = _items({"F_Normal": 30, "R_Breakage": 30})

    assert split_dataset(items, seed=7) == split_dataset(list(reversed(items)), seed=7)


def test_different_seed_gives_a_different_split():
    items = _items({"F_Normal": 30, "R_Breakage": 30})

    assert split_dataset(items, seed=7) != split_dataset(items, seed=8)


# ---------- מדדים ----------


def test_evaluate_counts_damaged_as_the_positive_label():
    # 1 = פגוע, 0 = תקין
    labels = [1, 1, 1, 1, 0, 0, 0, 0]
    probs = [0.9, 0.8, 0.6, 0.2, 0.7, 0.3, 0.1, 0.05]

    result = evaluate(labels, probs, threshold=0.5)

    assert (result["tp"], result["fn"], result["fp"], result["tn"]) == (3, 1, 1, 3)
    assert result["recall"] == pytest.approx(0.75)
    assert result["precision"] == pytest.approx(0.75)
    assert result["accuracy"] == pytest.approx(0.75)


def test_probability_equal_to_the_threshold_is_damaged():
    result = evaluate([1, 0], [0.5, 0.4], threshold=0.5)

    assert result["tp"] == 1


def test_precision_without_any_damaged_prediction_is_zero():
    result = evaluate([1, 0], [0.1, 0.2], threshold=0.5)

    assert result["precision"] == 0


# ---------- בחירת הסף ----------


def test_threshold_is_the_highest_that_reaches_the_target_recall():
    labels = [1] * 10 + [0] * 10
    probs = [0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55, 0.3] + [0.5] * 5 + [0.1] * 5

    threshold = choose_threshold(labels, probs, min_recall=0.9)

    # 9 מתוך 10 הפגועות הן 0.55 ומעלה. הסף הכי גבוה שתופס 90% הוא 0.55.
    assert threshold == pytest.approx(0.55)
    assert evaluate(labels, probs, threshold)["recall"] >= 0.9


def test_threshold_without_damaged_examples_stops():
    with pytest.raises(ValueError):
        choose_threshold([0, 0], [0.1, 0.2], min_recall=0.9)


# ---------- החלוקה ששמרנו מהאימון ----------


def test_saved_split_has_no_overlap_and_keeps_label_ratios():
    import json
    from collections import Counter

    split_file = Path(__file__).parents[1] / "results" / "split.json"
    split = json.loads(split_file.read_text(encoding="utf-8"))
    names = {part: {name for name, _ in rows} for part, rows in split.items()}

    assert {part: len(rows) for part, rows in split.items()} == {
        "train": 1599,
        "val": 343,
        "test": 343,
    }
    assert not names["train"] & names["val"]
    assert not names["train"] & names["test"]
    assert not names["val"] & names["test"]
    total = Counter(label for rows in split.values() for _, label in rows)
    for part, share in (("train", 0.70), ("val", 0.15), ("test", 0.15)):
        counts = Counter(label for _, label in split[part])
        for label, count in total.items():
            assert abs(counts[label] / count - share) < 0.02, (part, label)
