"""המסגרת של האפליקציה: מה שמופיע בכל מסך."""

import streamlit as st

APP_TITLE = "יועץ לקניית רכב יד 2"
SAMPLE_DATA_NOTICE = "הנתונים כאן הם נתוני דוגמה, וההמלצה לא אמיתית."

# ב-Streamlit אין הגדרה של כיוון הכתיבה, ולכן קובעים אותו ב-CSS.
# stElementContainer: שם Streamlit מצמיד כל רכיב לשמאל.
RIGHT_TO_LEFT_STYLE = """
<style>
.stApp { direction: rtl; }
.stApp, .stApp [data-testid="stElementContainer"] { text-align: right; }
</style>
"""


def show_app() -> None:
    st.set_page_config(page_title=APP_TITLE)
    st.html(RIGHT_TO_LEFT_STYLE)
    st.title(APP_TITLE)
    st.info(SAMPLE_DATA_NOTICE)
