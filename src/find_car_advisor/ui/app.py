"""הממשק: מעביר את הקונה במסעות 1 עד 5.

הממשק רק מציג ושולח. כל הלוגיקה ברכיבים.
דף אחד, שזוכר באיזה שלב הקונה נמצא (סעיף 5 בתכנון של השלד הדק).
מריצים: streamlit run src/find_car_advisor/ui/app.py
"""

import streamlit as st

from find_car_advisor.data_loading.load import load_records
from find_car_advisor.entities import BuyerPreferences
from find_car_advisor.image_analysis.analyze import analyze_listing
from find_car_advisor.listing_search.search import search_listings
from find_car_advisor.llm.explanations import explain_model
from find_car_advisor.llm.profiles import (
    build_buyer_listing_profile,
    build_buyer_model_profile,
)
from find_car_advisor.model_search.search import search_models
from find_car_advisor.recommendation.recommend import recommend
from find_car_advisor.ui.budget import gave_only_budget, has_budget

FEATURES = ["משפחתי", "חסכוני בדלק", "רכב עירוני קטן", "גיר אוטומטי"]
SOFT_HINT = "ככל שתכתוב יותר, התוצאות יהיו מדויקות יותר"
NO_BUDGET = "כדי לחפש, כתוב או סמן תקציב."
NO_MODEL = "סמן לפחות דגם אחד כדי להמשיך."


@st.cache_resource
def records():
    return load_records()


def start_over() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.session_state.step = "preferences"


def go_to(step: str) -> None:
    st.session_state.step = step
    st.rerun()


def preferences_screen() -> None:
    st.header("מה אתה מחפש?")
    text = st.text_area("כתוב בחופשיות: תקציב, למה צריך את הרכב, מה חשוב לך", key="text")
    budget = st.number_input(
        "תקציב בשקלים", min_value=0, step=1000, value=None, key="budget"
    )
    st.write("מה חשוב לך?")
    features = [
        feature
        for i, feature in enumerate(FEATURES)
        if st.checkbox(feature, key=f"feature_{i}")
    ]
    if st.button("חפש דגמים", key="search"):
        preferences = BuyerPreferences(text=text, budget=budget or None, features=features)
        if not has_budget(preferences):
            st.warning(NO_BUDGET)
            return
        models, _ = records()
        profile = build_buyer_model_profile(preferences)
        st.session_state.preferences = preferences
        st.session_state.ranked_models = [
            (model, explain_model(profile, model)) for model in search_models(profile, models)
        ]
        go_to("models")


def models_screen() -> None:
    if gave_only_budget(st.session_state.preferences):
        st.info(SOFT_HINT)
    st.header("דגמים שמתאימים לך")
    ranked = st.session_state.ranked_models
    for rank, (model, explanation) in enumerate(ranked, start=1):
        st.checkbox(f"{rank}. {model.display_name}", key=f"model_{model.id}")
        st.caption(explanation)
    if st.button("הצג מודעות", key="show_listings"):
        selected = [m.id for m, _ in ranked if st.session_state.get(f"model_{m.id}")]
        if not selected:
            st.warning(NO_MODEL)
            return
        _, listings = records()
        profile = build_buyer_listing_profile(st.session_state.preferences, selected)
        st.session_state.listing_profile = profile
        st.session_state.listings = search_listings(profile, selected, listings)
        go_to("listings")


def listings_screen() -> None:
    st.header("מודעות")
    models, _ = records()
    names = {model.id: model.display_name for model in models}
    for rank, listing in enumerate(st.session_state.listings, start=1):
        st.markdown(
            f"**{rank}. {names[listing.model_id]}** · {listing.price:,} ₪ · "
            f"{listing.year} · {listing.mileage_km:,} ק\"מ · יד {listing.hand}"
        )
        st.caption(listing.text)
        if st.button("נתח את המודעה", key=f"analyze_{listing.id}"):
            analysis = analyze_listing(listing)
            st.session_state.analysis = analysis
            st.session_state.recommendation = recommend(
                analysis, st.session_state.listing_profile, listing
            )
            go_to("result")


def result_screen() -> None:
    analysis = st.session_state.analysis
    recommendation = st.session_state.recommendation
    st.header("ניתוח המודעה")
    st.markdown(f"מצב הרכב: {analysis.condition.label}")
    st.markdown(f"תמונות שסומנו כפגועות: {analysis.condition.damaged_count}")
    st.header("המלצה")
    st.metric("ציון", f"{recommendation.score:g} מתוך 10")
    st.markdown(recommendation.explanation)
    st.warning(recommendation.disclaimer)


SCREENS = {
    "preferences": preferences_screen,
    "models": models_screen,
    "listings": listings_screen,
    "result": result_screen,
}


def main() -> None:
    st.set_page_config(page_title="find-car-advisor")
    st.markdown(
        "<style>.stApp { direction: rtl; text-align: right; }</style>",
        unsafe_allow_html=True,
    )
    st.title("יועץ לקניית רכב יד 2")
    st.session_state.setdefault("step", "preferences")
    SCREENS[st.session_state.step]()
    st.divider()
    st.button("חיפוש חדש", key="new_search", on_click=start_over)


main()
