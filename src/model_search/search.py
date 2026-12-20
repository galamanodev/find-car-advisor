"""חיפוש דגמים. עוד אין חיפוש: חוזרים הדגמים הראשונים, לפי הסדר באינדקס."""

from src.entities import BuyerToModelProfile

MODELS_TO_SHOW = 3


def search_models(profile: BuyerToModelProfile, text: str, model_index: list[str]) -> list[str]:
    """מחזיר את מזהי הדגמים, מהמתאים ביותר לפחות מתאים."""
    return model_index[:MODELS_TO_SHOW]
