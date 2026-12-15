"""מסך הדגמים (מסע 2)."""

import streamlit as st

from src.entities import CarModel
from src.listing_search.search import search_listings
from src.ui.journey import Journey, ModelResult, go_to
from src.ui.startup import load_app_data


def show_models(journey: Journey) -> None:
    data, build = load_app_data()
    models = {model.id: model for model in data.models}

    st.header("הדגמים שמתאימים לך")
    chosen_model_ids = []
    for result in journey.model_results:
        is_chosen = _show_model(models[result.model_id], result, journey.chosen_model_ids)
        if is_chosen:
            chosen_model_ids.append(result.model_id)
    # נשמר בכל סימון ולא רק ב"המשך", כדי שהסימונים יישארו גם אחרי "חזרה".
    journey.chosen_model_ids = chosen_model_ids

    with st.container(horizontal=True):
        go_on = st.button("המשך", key="continue_from_models", type="primary")
        go_back = st.button("חזרה", key="back_from_models")
    if go_back:
        go_to(journey, "preferences")
    if go_on:
        if not journey.chosen_model_ids:
            st.error("כדי להמשיך, צריך לסמן לפחות דגם אחד.")
            return
        if journey.chosen_model_ids != journey.searched_model_ids:
            journey.searched_model_ids = journey.chosen_model_ids
            journey.listing_ids = search_listings(
                journey.listing_profile, journey.chosen_model_ids, build.listing_index
            )
            journey.result = None
        go_to(journey, "listings")


def _show_model(model: CarModel, result: ModelResult, chosen_model_ids: list[str]) -> bool:
    """מציג דגם אחד, ומחזיר אם הקונה סימן אותו."""
    key = f"model_{model.id}"
    st.session_state.setdefault(key, model.id in chosen_model_ids)
    name = f"{model.manufacturer} {model.name}"
    with st.container(border=True):
        st.subheader(name)
        st.caption(f"שנת {model.year}, {model.trim}. מחיר משוער: {model.estimated_price:,} ₪")
        st.markdown(result.explanation)
        return st.checkbox(f"להציג מודעות של {name}", key=key)
