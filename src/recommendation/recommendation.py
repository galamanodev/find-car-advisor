"""המלצה. בשלד הדק אין חישוב, והציון קבוע."""

from src.entities import BuyerToListingProfile, CarCondition, ListingProfile, Recommendation
from src.llm.explanations import explain_recommendation

# המשפט הקבוע מ-docs/product.md. בדיקה מוודאת שהוא זהה.
DISCLAIMER = (
    "ההמלצה נוצרה על ידי מערכת בינה מלאכותית ועלולה לטעות. לפני קנייה, מומלץ לבדוק את הרכב במכון."
)
SAMPLE_SCORE = 7


def recommend(
    condition: CarCondition, buyer_profile: BuyerToListingProfile, listing_profile: ListingProfile
) -> Recommendation:
    return Recommendation(
        score=SAMPLE_SCORE,
        explanation=explain_recommendation(SAMPLE_SCORE, condition, buyer_profile, listing_profile),
        disclaimer=DISCLAIMER,
    )
