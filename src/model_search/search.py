"""חיפוש דגמים. בשלד הדק אין חיפוש: חוזרים כל הדגמים, לפי הסדר באינדקס."""

from src.entities import BuyerToModelProfile


def search_models(profile: BuyerToModelProfile, text: str, model_index: list[str]) -> list[str]:
    """מחזיר את מזהי הדגמים, מהמתאים ביותר לפחות מתאים."""
    return list(model_index)
