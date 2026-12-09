"""מודלי שפה: הסברים שכותב Claude.

תחליף: מחזיר טקסט קבוע. פיצ'ר 4 (חיפוש דגמים) ופיצ'ר 9 (המלצה) מחליפים את התוכן.
"""

from find_car_advisor.entities import (
    CarModel,
    ImageAnalysis,
    Listing,
    ListingProfile,
    ModelProfile,
)

MODEL_EXPLANATION = "הסבר זמני: כאן יופיע למה הדגם מתאים לך."
RECOMMENDATION_EXPLANATION = "הסבר זמני: כאן יופיע מה נמצא בתמונות, למה לקנות, ומה לבדוק."


def explain_model(profile: ModelProfile, model: CarModel) -> str:
    return MODEL_EXPLANATION


def explain_recommendation(
    analysis: ImageAnalysis, buyer_profile: ListingProfile, listing: Listing
) -> str:
    return RECOMMENDATION_EXPLANATION
