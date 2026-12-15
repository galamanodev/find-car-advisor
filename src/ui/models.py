"""מסך הדגמים (מסע 2)."""

import streamlit as st

from src.ui.journey import Journey
from src.ui.startup import load_app_data


def show_models(journey: Journey) -> None:
    data, _ = load_app_data()
    models = {model.id: model for model in data.models}

    st.header("הדגמים שמתאימים לך")
    for result in journey.model_results:
        model = models[result.model_id]
        with st.container(border=True):
            st.subheader(f"{model.manufacturer} {model.name}")
            st.caption(f"שנת {model.year}, {model.trim}. מחיר משוער: {model.estimated_price:,} ₪")
            st.markdown(result.explanation)
