"""טעינת נתונים: הופכת את קובצי הדגמים והמודעות לרשומות."""

import json
import re
from pathlib import Path

from src.entities import CarData, ModelImage

DATA_DIR = Path(__file__).parents[2] / "data"
REAL_DATA_DIR = DATA_DIR / "real"
# נתוני הדוגמה המומצאים. הבדיקות של הקוד רצות עליהם.
SAMPLE_DATA_DIR = DATA_DIR / "sample"

# טלפון ישראלי: מתחיל ב-0 או ב-972+, ואחריו קידומת ושבע ספרות, עם או בלי מקפים ורווחים.
PHONE = re.compile(r"(?:\+972[-\s]?|\b0)(?:5\d|7\d|[2-489])[-\s]?\d{3}[-\s]?\d{4}\b")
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
