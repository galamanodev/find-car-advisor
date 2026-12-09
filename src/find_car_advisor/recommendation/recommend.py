"""המלצה: מחשבת ציון, ומבקשת הסבר.

תחליף: ציון קבוע. פיצ'ר 9 (המלצה) מחליף את החישוב.
"""

from find_car_advisor.entities import (
    ImageAnalysis,
    Listing,
    ListingProfile,
    Recommendation,
)
from find_car_advisor.llm.explanations import explain_recommendation

DISCLAIMER = (
    "ההמלצה נוצרה על ידי מערכת בינה מלאכותית ועלולה לטעות. "
    "לפני קנייה, מומלץ לבדוק את הרכב במכון."
)
FIXED_SCORE = 7.0


def recommend(
    analysis: ImageAnalysis, buyer_profile: ListingProfile, listing: Listing
) -> Recommendation:
    return Recommendation(
        score=FIXED_SCORE,
        explanation=explain_recommendation(analysis, buyer_profile, listing),
        disclaimer=DISCLAIMER,
    )
