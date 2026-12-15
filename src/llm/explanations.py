"""מודלי שפה: כתיבת ההסברים לקונה. בשלד הדק אין מודל, והטקסט קבוע."""

from src.entities import (
    BuyerToListingProfile,
    BuyerToModelProfile,
    CarCondition,
    ListingProfile,
    ModelProfile,
)


def explain_model(buyer_profile: BuyerToModelProfile, model_profile: ModelProfile) -> str:
    return f"{model_profile.model_name} מתאים למה שביקשת. זה הסבר קבוע לדוגמה."


def explain_recommendation(
    score: int,
    condition: CarCondition,
    buyer_profile: BuyerToListingProfile,
    listing_profile: ListingProfile,
) -> str:
    return (
        "זה הסבר קבוע לדוגמה.\n\n"
        "**מה נמצא בתמונות:** נזק באחת התמונות.\n\n"
        "**למה לקנות:** המודעה מתאימה למה שביקשת.\n\n"
        "**מה לבדוק:** כמה יעלה לתקן את הנזק."
    )
