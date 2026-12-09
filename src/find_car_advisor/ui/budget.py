"""כלל פשוט וזמני לבדיקת התקציב, לפי סעיף 6 בתכנון של השלד הדק.

בטקסט החופשי הכלל רק מחפש מספר, ולכן "רכב עם 7 מושבים" ייחשב כאילו יש בו תקציב.
בפיצ'ר 2 (פרופילים בלי אימון) מודל השפה מחליף את הכלל, ומזהה תקציב מתוך הבנת הטקסט.
"""

import re

from find_car_advisor.entities import BuyerPreferences

# מילים שמופיעות בדרך כלל ליד תקציב, ולא אומרות שום דבר נוסף על מה שהקונה מחפש.
BUDGET_WORDS = {"עד", "תקציב", "אלף", "אלפים", "ש", "ח", "שח", "שקל", "שקלים", "בערך", "כ", "k"}


def has_budget(preferences: BuyerPreferences) -> bool:
    return preferences.budget is not None or any(ch.isdigit() for ch in preferences.text)


def gave_only_budget(preferences: BuyerPreferences) -> bool:
    """האם הקונה נתן תקציב, בלי שום העדפה אחרת."""
    if not has_budget(preferences) or preferences.features:
        return False
    words = re.findall(r"[^\W\d_]+", preferences.text.lower())
    return all(word in BUDGET_WORDS for word in words)
