"""ישויות המידע שעוברות בין הרכיבים. ההסבר על כל אחת: docs/architecture.md."""

from pathlib import Path
from typing import Literal, get_args

from pydantic import BaseModel

Tag = Literal[
    "family",
    "spacious",
    "compact",
    "economical",
    "sporty",
    "offroad",
    "safe",
    "reliable",
    "luxury",
    "cheap",
]
TAGS: tuple[Tag, ...] = get_args(Tag)


class CarModel(BaseModel):
    """דגם: רשומה ממאגר הדגמים."""

    id: str
    manufacturer: str
    name: str
    year: int
    trim: str
    estimated_price: int
    seats: int
    fuel: str
    gearbox: str
    body_type: str
    drive_4x4: bool


class Listing(BaseModel):
    """מודעה: רשומה ממאגר המודעות."""

    id: str
    model_id: str
    price: int
    year: int
    mileage_km: int
    hand: int
    area: str
    text: str
    images: list[Path]


class CarData(BaseModel):
    """כל הרשומות שטעינת הנתונים מחזירה."""

    models: list[CarModel]
    listings: list[Listing]


class BuyerToModelProfile(BaseModel):
    """פרופיל קונה לדגם. השדות והתגיות: experiments/midterm-llm/data/schema.json."""

    budget_min: int | None = None
    budget_max: int | None = None
    year_min: int | None = None
    year_max: int | None = None
    seats_min: int | None = None
    fuel: list[str] | None = None
    gearbox: str | None = None
    body_type: list[str] | None = None
    brands: list[str] | None = None
    drive_4x4: bool | None = None
    tags: list[Tag] = []


class ModelProfile(BuyerToModelProfile):
    """פרופיל דגם: אותו מבנה כמו פרופיל קונה לדגם, ועוד שם הדגם."""

    model_id: str
    model_name: str


class BuyerToListingProfile(BaseModel):
    """פרופיל קונה למודעה."""

    price: int | None = None
    year: int | None = None
    mileage_km: int | None = None
    hand: int | None = None
    area: str | None = None
    notes: str = ""


class ListingProfile(BuyerToListingProfile):
    """פרופיל מודעה: אותו מבנה כמו פרופיל קונה למודעה, ועוד הזיהוי של המודעה."""

    listing_id: str
    model_id: str
