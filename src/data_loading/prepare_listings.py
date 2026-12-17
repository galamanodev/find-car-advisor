"""מנקה את המודעות שגל ועומר אספו מיד 2, ואומר מה עוד חסר. רץ במחשב של מפתח:

    python -m src.data_loading.prepare_listings <קובץ> [<קובץ> ...]

התוצאה נשמרת ב-data/real/collected_listings.json. הכללים לאיסוף: האפיון, sdlc/feature/data-loading/spec.md.
"""

import json
import re
import sys
from pathlib import Path

from src.data_loading.build_models import REAL_DATA_DIR
from src.data_loading.loader import remove_phones

# זמני, עד שהמילון של משימה 2 קיים: השם של כל אחד מ-10 הדגמים ביד 2, והשם שלו במאגר הדגמים.
YAD2_MODEL_NAMES = {
    ("טויוטה", "קורולה"): "COROLLA",
    ("קיה", "פיקנטו"): "PICANTO",
    ("קיה", "ספורטז'"): "SPORTAGE",
    ("סקודה", "אוקטביה"): "OCTAVIA",
    ("יונדאי", "i10"): "I10",
    ("מיצובישי", "אאוטלנדר"): "OUTLANDER",
    ("יונדאי", "טוסון"): "TUCSON",
    ("יונדאי", "איוניק"): "IONIQ",
    ("יונדאי", "i20"): "I20",
    ("טויוטה", "יאריס"): "YARIS",
}

# מחיר נמוך מזה הוא תשלום חודשי של סוחר, ולא מחיר מלא.
MIN_FULL_PRICE = 5000

# הדרישות מהאפיון. אפשר יותר מ-5 מודעות לדגם.
LISTINGS_PER_MODEL = 5
MIN_YEARS_PER_MODEL = 3
MIN_DAMAGED = 5
MIN_IMAGES = 2

# ביד 2 שם הדגם מגיע עם היד והקילומטראז', למשל "טוסון שנת ראשונה 89,720 ק״מ".
HAND_AND_MILEAGE = re.compile(r"\s+שנת\s+\S+\s+[\d,]+\s+ק״מ\s*$")
# מודעות של סוחרים לא מציינות אזור, אלא "כל הארץ".
WHOLE_COUNTRY = "כל הארץ"
TRAILING_COMMA = re.compile(r",(\s*[\]}])")


def read_collected(path: Path) -> list[dict]:
    """קורא קובץ שאספנו. פסיק מיותר לפני סוגר נמחק, כי הוא נפוץ בקובץ שנכתב ביד."""
    return json.loads(TRAILING_COMMA.sub(r"\1", path.read_text(encoding="utf-8")))


def prepare(collected: list[dict]) -> list[dict]:
    """מנקה את המודעות, מוחק כפילויות, ומשאיר רק מודעות של 10 הדגמים עם מחיר מלא."""
    by_id = {}
    for raw in collected:
        listing = _clean(raw)
        if listing["model_name"] and listing["price"] >= MIN_FULL_PRICE:
            by_id.setdefault(listing["id"], listing)
    return list(by_id.values())


def missing(listings: list[dict]) -> list[str]:
    """מה עוד חסר כדי לעמוד בדרישות של האפיון. רשימה ריקה: אין חסר."""
    report = []
    for model_name in YAD2_MODEL_NAMES.values():
        of_model = [listing for listing in listings if listing["model_name"] == model_name]
        listings_needed = LISTINGS_PER_MODEL - len(of_model)
        years_needed = MIN_YEARS_PER_MODEL - len({listing["year"] for listing in of_model})
        needs = []
        if listings_needed > 0:
            needs.append(f"חסרות {listings_needed} מודעות")
        if years_needed > 0:
            needs.append(f"חסרות {years_needed} שנים שונות")
        if needs:
            report.append(f"{model_name}: {'; '.join(needs)}")

    damaged_needed = MIN_DAMAGED - sum(listing["shows_damage"] for listing in listings)
    if damaged_needed > 0:
        report.append(f"מודעות עם נזק: חסרות {damaged_needed}")
    for listing in listings:
        if len(listing["image_urls"]) < MIN_IMAGES:
            report.append(f"{listing['id']}: פחות מ-{MIN_IMAGES} תמונות")
        if not listing["text"].strip():
            report.append(f"{listing['id']}: אין טקסט")
    return report


def _clean(raw: dict) -> dict:
    url = raw["url"].split("?")[0]
    model = HAND_AND_MILEAGE.sub("", raw["model"]).strip()
    return {
        "id": f"yad2-{url.rstrip('/').rsplit('/', 1)[-1]}",
        "url": url,
        "manufacturer": raw["manufacturer"],
        "model": model,
        "model_name": YAD2_MODEL_NAMES.get((raw["manufacturer"], model)),
        "year": raw["year"],
        "price": raw["price"],
        "mileage_km": raw["mileage_km"],
        "hand": raw["hand"],
        "area": "" if raw["area"] == WHOLE_COUNTRY else raw["area"],
        "text": remove_phones(raw["text"]),
        "image_urls": raw["image_urls"],
        "shows_damage": raw["shows_damage"],
        "damage_note": raw["damage_note"],
    }


def main(paths: list[str]) -> None:
    collected = [raw for path in paths for raw in read_collected(Path(path))]
    listings = prepare(collected)
    path = REAL_DATA_DIR / "collected_listings.json"
    path.write_text(json.dumps(listings, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"נשמרו {len(listings)} מודעות ב-{path}")
    print("\n".join(missing(listings)) or "אין חסר")


if __name__ == "__main__":
    main(sys.argv[1:])
