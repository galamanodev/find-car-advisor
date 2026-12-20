"""טעינת נתונים: הופכת את קובצי הדגמים והמודעות לרשומות."""

import json
import re
from pathlib import Path

from src.entities import CarData, ModelImage

DATA_DIR = Path(__file__).parents[2] / "data"
REAL_DATA_DIR = DATA_DIR / "real"
# נתוני הדוגמה המומצאים. הבדיקות של הקוד רצות עליהם.
SAMPLE_DATA_DIR = DATA_DIR / "sample"

# בין הספרות של טלפון יכולים להיות מקפים, נקודות ורווחים.
_GAP = r"[-–.\s]{0,3}"
# אחרי הקידומת יכול להיות גם לוכסן, כמו 050/1234567.
_AFTER_PREFIX = r"[-–./\s]{0,3}"
PHONE = re.compile(
    # לא באמצע מספר ארוך יותר. מותר שהטלפון יהיה צמוד למילה, כמו "טל050".
    r"(?<!\d)(?:"
    # 0 או קידומת של ישראל, ואז נייד עם 7 ספרות בכל חלוקה, או קווי בחלוקה של 3 ו-4.
    # החלוקה קבועה כדי ש"טסט עד 04.2027 120 אלף" לא ייחשב טלפון.
    rf"(?:\+?972{_GAP}(?:\(0\))?|\(?0)(?:"
    rf"[57]\d\)?{_AFTER_PREFIX}(?:\d{{3}}{_GAP}\d{{4}}|\d{{4}}{_GAP}\d{{3}}|\d{{3}}{_GAP}\d{{2}}{_GAP}\d{{2}}"
    rf"|\d{{2}}{_GAP}\d{{2}}{_GAP}\d{{3}}|\d{{2}}{_GAP}\d{{3}}{_GAP}\d{{2}})"
    rf"|[2-489]\)?{_AFTER_PREFIX}\d{{3}}{_GAP}\d{{4}})"
    # מספרים של עסקים: 1-700, 1-800 וכוכבית. כוכבית ליד שנה, כמו *2022, היא לא טלפון.
    rf"|1-[78]00{_GAP}(?:\d{{3}}{_GAP}\d{{3}}|\d{{2}}{_GAP}\d{{2}}{_GAP}\d{{2}})"
    r"|1[78]00\d{6}"
    r"|\*(?!19|20)\d{4}"
    r"|(?<![\d,.])(?!19|20)\d{4}\*"
    r")(?!\d)"
)
REMOVED = "[הוסר]"


def remove_phones(text: str) -> str:
    """מוחק מספרי טלפון מטקסט שכתב מוכר. לפי docs/architecture.md, טלפון לא נכנס למאגר."""
    return PHONE.sub(REMOVED, text)


def load_data(data_dir: Path) -> CarData:
    """קורא את models.json ואת listings.json. נתיבי התמונות במודעות הם יחסיים לתיקייה."""
    data = CarData(
        models=_read_json(data_dir / "models.json"),
        listings=_read_json(data_dir / "listings.json"),
    )
    images = _read_model_images(data_dir)
    for model in data.models:
        model.image = images.get((model.manufacturer, model.name))
    model_ids = {model.id for model in data.models}
    for listing in data.listings:
        if listing.model_id not in model_ids:
            raise ValueError(f"המודעה {listing.id} שייכת לדגם שלא קיים: {listing.model_id}")
        listing.images = [data_dir / image for image in listing.images]
        listing.text = remove_phones(listing.text)
    return data


def _read_model_images(data_dir: Path) -> dict[tuple[str, str], ModelImage]:
    """התמונה של כל דגם, אחת לכל השנים שלו. לנתוני הדוגמה אין תמונות של דגמים."""
    path = data_dir / "model_images.json"
    if not path.exists():
        return {}
    rows = _read_json(path)
    return {
        (row["manufacturer"], row["name"]): ModelImage(**{**row, "file": data_dir / row["file"]})
        for row in rows
    }


def _read_json(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))
