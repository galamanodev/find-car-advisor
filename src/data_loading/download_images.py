"""מוריד את התמונות של המודעות לתיקייה אחת, כדי לעבור עליהן ולחפש נזק. רץ במחשב של מפתח:

    python -m src.data_loading.download_images

קורא את data/real/collected_listings.json ושומר ב-data/unblurred_images/.
התיקייה לא נכנסת ל-git, כי מספרי הרישוי בתמונות עוד לא מטושטשים.
"""

import time
import urllib.request
from collections.abc import Callable
from pathlib import Path

from src.data_loading.build_models import REAL_DATA_DIR
from src.data_loading.prepare_listings import read_collected

UNBLURRED_DIR = Path(__file__).parents[2] / "data" / "unblurred_images"
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
# השהיה בין הורדות, כדי לא להעמיס על השרת של יד 2.
PAUSE_SECONDS = 0.5


def image_files(listing: dict) -> list[tuple[str, str]]:
    """לכל תמונה: הקישור, ושם הקובץ. השם אומר של איזה דגם, שנה ומודעה התמונה."""
    files = []
    for number, url in enumerate(listing["image_urls"], start=1):
        suffix = Path(url.split("?")[0]).suffix.lower()
        extension = suffix if suffix in IMAGE_EXTENSIONS else ".jpg"
        name = f"{listing['model_name']}_{listing['year']}_{listing['id']}_{number:02d}{extension}"
        files.append((url, name))
    return files


def download_all(listings: list[dict], folder: Path, fetch: Callable[[str], bytes]) -> int:
    """שומר את כל התמונות בתיקייה אחת. תמונה שכבר קיימת לא יורדת שוב. מחזיר כמה ירדו."""
    folder.mkdir(parents=True, exist_ok=True)
    downloaded = 0
    for listing in listings:
        for url, name in image_files(listing):
            path = folder / name
            if not path.exists():
                path.write_bytes(fetch(url))
                downloaded += 1
    return downloaded


def _fetch(url: str) -> bytes:
    time.sleep(PAUSE_SECONDS)
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def main() -> None:
    listings = read_collected(REAL_DATA_DIR / "collected_listings.json")
    downloaded = download_all(listings, UNBLURRED_DIR, _fetch)
    print(f"ירדו {downloaded} תמונות חדשות ל-{UNBLURRED_DIR}")


if __name__ == "__main__":
    main()
