"""טעינת נתונים: קוראת את קובצי הדגמים והמודעות, והופכת כל שורה לרשומה.

בשלד הדק היא קוראת את נתוני הדוגמה. פיצ'ר 1 (טעינת נתונים) מוסיף את הנתונים האמיתיים.
"""

import json
from pathlib import Path

from find_car_advisor.entities import CarModel, Listing

SAMPLE_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "sample"


def load_records(data_dir: Path = SAMPLE_DATA_DIR) -> tuple[list[CarModel], list[Listing]]:
    models_raw = json.loads((data_dir / "models.json").read_text(encoding="utf-8"))
    listings_raw = json.loads((data_dir / "listings.json").read_text(encoding="utf-8"))
    models = [CarModel.model_validate(row) for row in models_raw]
    listings = [Listing.model_validate(row) for row in listings_raw]
    return models, listings
