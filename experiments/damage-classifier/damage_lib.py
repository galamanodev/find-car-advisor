"""קוד העזר של מחברת האימון של מסווג הנזק.

כאן נמצא רק מה שלא צריך מעבד גרפי, כדי שאפשר יהיה לבדוק אותו במחשב:
התוויות, מחיקת תמונות כפולות, החלוקה לאימון, אימות ובדיקה, המדדים ובחירת הסף.
"""

import hashlib
import random
from collections import defaultdict
from pathlib import Path

# התיקיות במאגר DrBimmer/comprehensive-car-damage, והתווית שלנו לכל אחת.
FOLDER_LABELS = {
    "F_Normal": "clean",
    "R_Normal": "clean",
    "F_Crushed": "damaged",
    "R_Crushed": "damaged",
    "F_Breakage": "damaged",
    "R_Breakage": "damaged",
}

SPLIT_RATIOS = {"train": 0.70, "val": 0.15}  # מה שנשאר הולך לבדיקה


def binary_label(folder: str) -> str:
    """מתרגם את שם התיקייה במאגר לתווית שלנו: damaged או clean."""
    if folder not in FOLDER_LABELS:
        raise ValueError(f"תיקייה לא מוכרת במאגר: {folder}")
    return FOLDER_LABELS[folder]


def remove_duplicates(paths: list[Path]) -> list[Path]:
    """משאיר עותק אחד מכל קובץ, לפי ה-hash של התוכן. שומר על הסדר, והעותק הראשון נשאר."""
    seen = set()
    kept = []
    for path in paths:
        digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            kept.append(path)
    return kept


def split_dataset(items: list[tuple[str, str]], seed: int) -> dict[str, list[tuple[str, str]]]:
    """מחלק ל-70% אימון, 15% אימות ו-15% בדיקה, בנפרד בתוך כל תווית מקורית.

    items: זוגות של (שם קובץ, התווית המקורית). התוצאה זהה לכל סדר של הקלט, עם אותו seed.
    """
    by_label = defaultdict(list)
    for item in sorted(items):
        by_label[item[1]].append(item)

    parts = {"train": [], "val": [], "test": []}
    rng = random.Random(seed)
    for label in sorted(by_label):
        group = by_label[label]
        rng.shuffle(group)
        n_train = round(len(group) * SPLIT_RATIOS["train"])
        n_val = round(len(group) * SPLIT_RATIOS["val"])
        parts["train"] += group[:n_train]
        parts["val"] += group[n_train : n_train + n_val]
        parts["test"] += group[n_train + n_val :]
    return parts


def evaluate(labels: list[int], probs: list[float], threshold: float) -> dict[str, float]:
    """המדדים בסף מסוים. 1 = פגוע, והוא התווית החיובית. הסתברות ששווה לסף נחשבת פגועה."""
    tp = fn = fp = tn = 0
    for label, prob in zip(labels, probs, strict=True):
        predicted = prob >= threshold
        if label == 1 and predicted:
            tp += 1
        elif label == 1:
            fn += 1
        elif predicted:
            fp += 1
        else:
            tn += 1
    total = tp + fn + fp + tn
    return {
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "recall": tp / (tp + fn) if tp + fn else 0.0,
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "accuracy": (tp + tn) / total if total else 0.0,
    }


def choose_threshold(labels: list[int], probs: list[float], min_recall: float) -> float:
    """הסף הכי גבוה שעדיין תופס לפחות min_recall מהתמונות הפגועות.

    סף גבוה יותר אומר פחות אזעקות שווא, ולכן לוקחים את הגבוה ביותר שעומד ביעד.
    """
    if 1 not in labels:
        raise ValueError("אין תמונות פגועות, ואי אפשר לבחור סף לפי recall")
    for threshold in sorted(set(probs), reverse=True):
        if evaluate(labels, probs, threshold)["recall"] >= min_recall:
            return threshold
    return min(probs)
