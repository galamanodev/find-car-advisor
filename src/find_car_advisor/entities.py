"""ישויות המידע של המערכת, לפי docs/architecture.md.

זו גרסה ראשונה ופשוטה. כל פיצ'ר באבן דרך 2 משנה את השדות של הישויות שלו.
"""

from typing import Literal

from pydantic import BaseModel, Field

ParamValue = str | int | float | bool
Label = Literal["פגוע", "תקין"]


class CarModel(BaseModel):
    """דגם: יצרן, דגם, שנה, גרסה, ונתונים טכניים."""

    id: str
    manufacturer: str
    model: str
    year: int = Field(ge=1900)
    trim: str = ""
    specs: dict[str, ParamValue] = {}

    @property
    def display_name(self) -> str:
        return f"{self.manufacturer} {self.model} {self.year}"


class Listing(BaseModel):
    """מודעה: מזהה, דגם, מחיר, שנה, קילומטראז', יד, טקסט ותמונות."""

    id: str
    model_id: str
    price: int = Field(ge=0)
    year: int = Field(ge=1900)
    mileage_km: int = Field(ge=0)
    hand: int = Field(ge=1)
    text: str = ""
    images: list[str] = []


class BuyerPreferences(BaseModel):
    """מה שהקונה הזין במסך ההעדפות: טקסט חופשי, תקציב ותיבות סימון."""

    text: str = ""
    budget: int | None = Field(default=None, gt=0)
    features: list[str] = []


class ModelProfile(BaseModel):
    """פרופיל קונה לדגם ופרופיל דגם: אותו מבנה. פרמטרים, והערות בטקסט חופשי."""

    params: dict[str, ParamValue] = {}
    notes: str = ""


class ListingProfile(BaseModel):
    """פרופיל קונה למודעה ופרופיל מודעה: אותו מבנה. פרמטרים, והערות בטקסט חופשי."""

    params: dict[str, ParamValue] = {}
    notes: str = ""


class ImageResult(BaseModel):
    """תוצאת תמונה: האם רלוונטית, תווית והסתברות."""

    image: str
    relevant: bool
    label: Label
    probability: float = Field(ge=0, le=1)


class VehicleCondition(BaseModel):
    """מצב הרכב: ערך אחד למודעה, ומספר התמונות שסומנו כפגועות."""

    label: Label
    damaged_count: int = Field(ge=0)


class ImageAnalysis(BaseModel):
    """התוצאה של ניתוח התמונות: תוצאה לכל תמונה, ומצב הרכב."""

    results: list[ImageResult] = []
    condition: VehicleCondition


class Recommendation(BaseModel):
    """המלצה: ציון, הסבר, והמשפט הקבוע מ-docs/product.md."""

    score: float = Field(ge=0, le=10)
    explanation: str
    disclaimer: str


class PrebuildResult(BaseModel):
    """מה שהבנייה מראש מייצרת: פרופיל לכל דגם ולכל מודעה."""

    model_profiles: dict[str, ModelProfile] = {}
    listing_profiles: dict[str, ListingProfile] = {}
