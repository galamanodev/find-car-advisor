"""מודלי שפה: בניית פרופילי הקונה.

תחליף: מחזיר פרופיל קבוע. פיצ'ר 2 (פרופילים בלי אימון) מחליף את התוכן.
"""

from find_car_advisor.entities import BuyerPreferences, ListingProfile, ModelProfile


def build_buyer_model_profile(preferences: BuyerPreferences) -> ModelProfile:
    return ModelProfile(params={}, notes="פרופיל זמני של קונה לדגם")


def build_buyer_listing_profile(
    preferences: BuyerPreferences, model_ids: list[str]
) -> ListingProfile:
    return ListingProfile(params={}, notes="פרופיל זמני של קונה למודעה")
