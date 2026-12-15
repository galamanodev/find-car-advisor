"""מסך ההעדפות (מסע 1)."""

import streamlit as st

from src.entities import TAGS, BuyerRequest, Tag
from src.llm.explanations import explain_model
from src.llm.profiles import build_buyer_to_listing_profile, build_buyer_to_model_profile
from src.model_search.search import search_models
from src.ui.journey import Journey, ModelResult, go_to
from src.ui.startup import load_app_data

TAG_LABELS: dict[Tag, str] = {
    "family": "משפחתי",
    "spacious": "מרווח",
    "compact": "קטן",
    "economical": "חסכוני",
    "sporty": "ספורטיבי",
    "offroad": "לשטח",
    "safe": "בטיחותי",
    "reliable": "אמין",
    "luxury": "יוקרתי",
    "cheap": "זול",
}
TAGS_PER_ROW = 5
BUDGET_STEP = 1000


def show_preferences(journey: Journey) -> None:
    st.header("מה חשוב לך ברכב?")
    request = _show_form(journey.request)

    if st.button("המשך", key="continue_from_preferences", type="primary"):
        problem = request.find_problem()
        if problem:
            st.error(problem)
            return
        if request != journey.request:
            _start_search(journey, request)
        go_to(journey, "models")


def _show_form(saved: BuyerRequest) -> BuyerRequest:
    text = st.text_area(
        "במילים שלך",
        value=saved.text,
        key="text",
        placeholder="למשל: רכב משפחתי וחסכוני, עד 80 אלף",
    )

    min_column, max_column = st.columns(2)
    with min_column:
        budget_min = _show_budget_field("תקציב מינימלי בשקלים", "budget_min", saved.budget_min)
    with max_column:
        budget_max = _show_budget_field("תקציב מקסימלי בשקלים", "budget_max", saved.budget_max)

    st.markdown("אפשר לסמן מה מתאים לך:")
    tags = []
    for row_start in range(0, len(TAGS), TAGS_PER_ROW):
        row = TAGS[row_start : row_start + TAGS_PER_ROW]
        for tag, column in zip(row, st.columns(TAGS_PER_ROW), strict=True):
            if column.checkbox(TAG_LABELS[tag], value=tag in saved.tags, key=f"tag_{tag}"):
                tags.append(tag)

    return BuyerRequest(text=text, budget_min=budget_min, budget_max=budget_max, tags=tags)


def _show_budget_field(label: str, key: str, saved: int | None) -> int | None:
    # בלי min_value: כשיש מינימום, הדפדפן לא שולח לנו ערך נמוך ממנו, ואי אפשר להציג הודעה.
    # הערך השמור לא נכנס ל-value: אז אי אפשר למחוק אותו, כי Streamlit מחזיר אותו לשדה.
    st.session_state.setdefault(key, saved)
    return st.number_input(label, value=None, step=BUDGET_STEP, key=key, placeholder="לא חובה")


def _start_search(journey: Journey, request: BuyerRequest) -> None:
    """מתחיל חיפוש חדש, ומוחק את מה שהקונה בחר אחרי החיפוש הקודם."""
    journey.request = request
    journey.listing_profile = build_buyer_to_listing_profile(request)
    journey.model_results = _find_models(request)
    journey.chosen_model_ids = []
    journey.searched_model_ids = []
    journey.listing_ids = []
    journey.result = None


def _find_models(request: BuyerRequest) -> list[ModelResult]:
    app_data = load_app_data()
    buyer_profile = build_buyer_to_model_profile(request)
    return [
        ModelResult(model_id, explain_model(buyer_profile, app_data.model_profiles[model_id]))
        for model_id in search_models(buyer_profile, request.text, app_data.model_index)
    ]
