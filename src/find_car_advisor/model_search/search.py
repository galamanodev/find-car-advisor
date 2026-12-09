"""חיפוש דגמים: מחפש בפרופילי הדגמים.

תחליף: מחזיר את כל הדגמים לפי הסדר שבקובץ. פיצ'ר 4 (חיפוש דגמים) מחליף את התוכן.
"""

from find_car_advisor.entities import CarModel, ModelProfile


def search_models(profile: ModelProfile, models: list[CarModel]) -> list[CarModel]:
    """מחזיר את הדגמים מדורגים: הראשון ברשימה הוא המתאים ביותר."""
    return list(models)
