"""מסך ההמלצה (מסע 5)."""

import streamlit as st

from src.entities import ImageAnalysis
from src.ui.journey import Journey, go_to
from src.ui.listing_details import show_listing_details
from src.ui.startup import load_app_data

IMAGE_LABELS = {"damaged": "פגוע", "clean": "תקין"}
HEATMAP_CAPTION = "באדום: איפה המודל ראה נזק"
ANALYSIS_FAILED = (
    "ניתוח התמונות נכשל, ואף תמונה של הרכב לא נבדקה. "
    "הציון לא מתחשב במצב הרכב, ולכן ההמלצה לא מדויקת."
)


def show_recommendation(journey: Journey) -> None:
    app_data = load_app_data()
    result = journey.result
    listing = app_data.listings[result.listing_id]
    model = app_data.models[listing.model_id]

    st.header("ההמלצה")
    show_listing_details(listing, model)
    if result.analysis.nothing_analyzed:
        # ההמלצה נשענת על מצב הרכב. בלי ניתוח, הקונה חייב לדעת שהיא לא מדויקת.
        st.error(ANALYSIS_FAILED, icon="⚠️")
    st.metric("ציון", f"{result.recommendation.score} מתוך 10")
    st.markdown(result.recommendation.explanation)

    if not result.analysis.nothing_analyzed:
        _show_images(result.analysis)
    st.warning(result.recommendation.disclaimer)
    if st.button("חזרה", key="back_from_recommendation"):
        go_to(journey, "listings")


def _show_images(analysis: ImageAnalysis) -> None:
    """מציג את התמונות שנותחו, ומתחת לכל תמונה פגועה את מפת החום שלה."""
    images = [image for image in analysis.images if image.relevant]
    damaged = analysis.condition.damaged_images
    st.markdown(f"{damaged} מתוך {len(images)} תמונות סומנו כפגועות:")
    if analysis.unreadable_images:
        st.markdown(
            f"{analysis.unreadable_images} מתוך {len(analysis.images)} תמונות לא נותחו, "
            "כי לא הצלחנו לקרוא אותן."
        )
    for image, column in zip(images, st.columns(len(images)), strict=True):
        column.image(str(image.image), caption=IMAGE_LABELS[image.label])
        if image.heatmap:
            column.image(str(image.heatmap), caption=HEATMAP_CAPTION)
