"""בנייה מראש: בונה את הפרופילים והאינדקסים, ושומרת אותם כקובץ.

בשלד הדק האינדקסים הם רשימות פשוטות. האינדקסים האמיתיים נבנים בפיצ'ר 3.
"""

from pathlib import Path

from pydantic import BaseModel

from src.entities import CarData, ListingProfile, ModelProfile
from src.llm.profiles import build_listing_profile, build_model_profile

BUILD_FILE = "build.json"


class Build(BaseModel):
    """התוצאה של הבנייה מראש."""

    model_profiles: list[ModelProfile]
    listing_profiles: list[ListingProfile]
    # מזהי הדגמים, לפי הסדר שבו הם יוצגו.
    model_index: list[str]
    # לכל מזהה של דגם: מזהי המודעות שלו, לפי הסדר שבו הן יוצגו.
    listing_index: dict[str, list[str]]


def save_build(data: CarData, build_dir: Path) -> None:
    listing_index = {model.id: [] for model in data.models}
    for listing in data.listings:
        listing_index[listing.model_id].append(listing.id)

    build = Build(
        model_profiles=[build_model_profile(model) for model in data.models],
        listing_profiles=[build_listing_profile(listing) for listing in data.listings],
        model_index=list(listing_index),
        listing_index=listing_index,
    )
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / BUILD_FILE).write_text(build.model_dump_json(indent=2), encoding="utf-8")


def load_build(build_dir: Path) -> Build:
    return Build.model_validate_json((build_dir / BUILD_FILE).read_text(encoding="utf-8"))
