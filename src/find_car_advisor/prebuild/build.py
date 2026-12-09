"""בנייה מראש: בונה את פרופילי הדגמים והמודעות ואת האינדקסים.

תחליף: פרופיל ריק לכל דגם ולכל מודעה. האפליקציה לא קוראת לה, כי היא רצה מראש.
פיצ'ר 3 (בנייה מראש) מחליף את התוכן.
"""

from find_car_advisor.entities import (
    CarModel,
    Listing,
    ListingProfile,
    ModelProfile,
    PrebuildResult,
)


def build_profiles_and_indexes(models: list[CarModel], listings: list[Listing]) -> PrebuildResult:
    return PrebuildResult(
        model_profiles={model.id: ModelProfile() for model in models},
        listing_profiles={listing.id: ListingProfile() for listing in listings},
    )
