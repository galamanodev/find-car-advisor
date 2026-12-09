"""חיפוש מודעות: מחפש בפרופילי המודעות של הדגמים שנבחרו.

תחליף: מחזיר את המודעות של הדגמים שנבחרו, לפי הסדר שבקובץ.
פיצ'ר 5 (חיפוש מודעות) מחליף את הדירוג.
"""

from find_car_advisor.entities import Listing, ListingProfile


def search_listings(
    profile: ListingProfile, model_ids: list[str], listings: list[Listing]
) -> list[Listing]:
    """מחזיר את המודעות מדורגות: הראשונה ברשימה היא המתאימה ביותר."""
    selected = set(model_ids)
    return [listing for listing in listings if listing.model_id in selected]
