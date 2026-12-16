"""חיפוש מודעות. בשלד הדק אין חיפוש: חוזרות כל המודעות של הדגמים שנבחרו."""

from src.entities import BuyerToListingProfile


def search_listings(
    profile: BuyerToListingProfile, model_ids: list[str], listing_index: dict[str, list[str]]
) -> list[str]:
    """מחזיר את מזהי המודעות, מהמתאימה ביותר לפחות מתאימה."""
    return [listing_id for model_id in model_ids for listing_id in listing_index[model_id]]
