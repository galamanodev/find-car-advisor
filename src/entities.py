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

# הערכים שמותרים בנתונים הטכניים של דגם. כמו ב-experiments/midterm-llm/data/schema.json.
Fuel = Literal["petrol", "diesel", "hybrid", "plugin_hybrid", "electric"]
Gearbox = Literal["automatic", "manual"]
BodyType = Literal["suv", "sedan", "hatchback", "station", "mpv", "kombi", "coupe", "convertible"]

# התקציב הכי נמוך שיכול להיות, בשקלים. כמו בנתונים של הניסוי: experiments/midterm-llm/data/schema.json.
MIN_BUDGET = 1000


class BuyerRequest(BaseModel):
    """בקשת הקונה: מה שהוא מילא במסך ההעדפות."""

    text: str = ""
    budget_min: int | None = None
    budget_max: int | None = None
    tags: list[Tag] = []

    def find_problem(self) -> str | None:
        """מחזיר הודעה לקונה אם אי אפשר להמשיך עם הבקשה, או None אם היא תקינה."""
        budgets = [budget for budget in (self.budget_min, self.budget_max) if budget is not None]
        if not (self.text.strip() or budgets or self.tags):
            return "כדי להמשיך, צריך למלא לפחות דבר אחד: טקסט, תקציב או תיבת סימון."
        if any(budget < MIN_BUDGET for budget in budgets):
            return (
                f"התקציב צריך להיות לפחות {MIN_BUDGET:,} ₪. אפשר לתקן אותו, או להשאיר את השדה ריק."
            )
        if len(budgets) == 2 and self.budget_min > self.budget_max:
            return "התקציב המינימלי גדול מהמקסימלי. צריך לתקן אחד מהם."
        return None


class ModelImage(BaseModel):
    """תמונה כללית של דגם, והקרדיט שהרישיון שלה דורש להציג."""

    file: Path
    author: str
    license: str
    license_url: str
    source: str


class CarModel(BaseModel):
    """דגם: רשומה ממאגר הדגמים."""

    id: str
    manufacturer: str
    name: str
    year: int
    trim: str
    estimated_price: int
    seats: int
    fuel: Fuel
    gearbox: Gearbox
    body_type: BodyType
    drive_4x4: bool
    image: ModelImage | None = None

    @property
    def full_name(self) -> str:
        return f"{self.manufacturer} {self.name}"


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


class ImageResult(BaseModel):
    """תוצאת תמונה. לתמונה לא רלוונטית אין תווית ואין הסתברות.

    מפת חום יש רק לתמונה פגועה: האזור שבו המודל ראה את הפגיעה.
    skip_reason: למה תמונה לא נותחה. מסנן התמונות של פיצ'ר 8 יוסיף סיבה משלו.
    """

    image: Path
    relevant: bool
    label: Literal["damaged", "clean"] | None = None
    damage_probability: float | None = None
    heatmap: Path | None = None
    skip_reason: Literal["unreadable", "classifier_failed"] | None = None


class CarCondition(BaseModel):
    """מצב הרכב: ערך אחד למודעה, ומספר התמונות שסומנו כפגועות."""

    damage: float
    damaged_images: int


class ImageAnalysis(BaseModel):
    """מה שניתוח התמונות מחזיר על מודעה אחת.

    classifier_failed: המסווג לא נטען, ולכן אף תמונה לא סווגה.
    unreadable_images: תמונות שאי אפשר היה לקרוא, למשל קובץ פגום או SVG.
    """

    images: list[ImageResult]
    condition: CarCondition
    classifier_failed: bool = False

    @property
    def unreadable_images(self) -> int:
        return sum(result.skip_reason == "unreadable" for result in self.images)

    @property
    def nothing_analyzed(self) -> bool:
        """אף תמונה לא קיבלה תווית. אז ההמלצה לא מבוססת על התמונות."""
        return not any(result.label for result in self.images)


class Recommendation(BaseModel):
    """המלצה. הציון הוא בין 1 ל-10."""

    score: int
    explanation: str
    disclaimer: str
