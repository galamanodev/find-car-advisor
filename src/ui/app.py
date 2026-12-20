"""המסגרת של האפליקציה: מה שמופיע בכל מסך."""

import streamlit as st

from src.ui.journey import get_journey
from src.ui.listings import show_listings
from src.ui.models import show_models
from src.ui.preferences import show_preferences
from src.ui.recommendation import show_recommendation
from src.ui.startup import load_app_classifier

APP_TITLE = "יועץ לקניית רכב יד 2"
DATA_NOTICE = "הדגמים, המודעות וסימון הנזק בתמונות כאן אמיתיים. החיפוש וההמלצה עוד לא."

# ב-Streamlit אין הגדרה של כיוון הכתיבה, ולכן קובעים אותו ב-CSS.
# stElementContainer: שם Streamlit מצמיד כל רכיב לשמאל.
RIGHT_TO_LEFT_STYLE = """
<style>
.stApp { direction: rtl; }
.stApp, .stApp [data-testid="stElementContainer"] { text-align: right; }
</style>
"""

SCREENS = {
    "preferences": show_preferences,
    "models": show_models,
    "listings": show_listings,
    "recommendation": show_recommendation,
}


def show_app() -> None:
    st.set_page_config(page_title=APP_TITLE)
    st.html(RIGHT_TO_LEFT_STYLE)
    st.title(APP_TITLE)
    st.info(DATA_NOTICE)
    _load_classifier_once_per_visit()

    journey = get_journey()
    SCREENS[journey.screen](journey)


def _load_classifier_once_per_visit() -> None:
    """טוען את מסווג הנזק כשהקונה נכנס, ולא בלחיצה הראשונה על "נתח את המודעה".

    פעם אחת לכל ביקור: אם הטעינה נכשלה, הניתוח עצמו ינסה שוב, ולא כל לחיצה באפליקציה.
    """
    if "classifier_loaded" not in st.session_state:
        with st.spinner("טוען את מסווג הנזק..."):
            load_app_classifier()
        st.session_state["classifier_loaded"] = True
