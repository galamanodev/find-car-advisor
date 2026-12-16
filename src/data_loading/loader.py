"""טעינת נתונים: הופכת את קובצי הדגמים והמודעות לרשומות."""

import json
from pathlib import Path

from src.entities import CarData

SAMPLE_DATA_DIR = Path(__file__).parents[2] / "data" / "sample"


def load_data(data_dir: Path) -> CarData:
    """קורא את models.json ואת listings.json. נתיבי התמונות במודעות הם יחסיים לתיקייה."""
    data = CarData(
        models=_read_json(data_dir / "models.json"),
        listings=_read_json(data_dir / "listings.json"),
    )
    model_ids = {model.id for model in data.models}
    for listing in data.listings:
        if listing.model_id not in model_ids:
            raise ValueError(f"המודעה {listing.id} שייכת לדגם שלא קיים: {listing.model_id}")
        listing.images = [data_dir / image for image in listing.images]
    return data


def _read_json(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))
