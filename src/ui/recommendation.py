"""מסך ההמלצה (מסע 5)."""

import streamlit as st

from src.entities import ImageAnalysis
from src.ui.journey import Journey, go_to
from src.ui.listing_details import show_listing_details
from src.ui.startup import load_app_data

IMAGE_LABELS = {"damaged": "פגוע", "clean": "תקין"}


def show_recommendation(journey: Journey) -> None:
    data, _ = load_app_data()
    result = journey.result
    listing = next(item for item in data.listings if item.id == result.listing_id)
    model = next(item for item in data.models if item.id == listing.model_id)

    st.header("ההמלצה")
    show_listing_details(listing, model)
    st.metric("ציון", f"{result.recommendation.score} מתוך 10")
    st.markdown(result.recommendation.explanation)

    _show_images(result.analysis)
    st.warning(result.recommendation.disclaimer)
    if st.button("חזרה", key="back_from_recommendation"):
        go_to(journey, "listings")


def _show_images(analysis: ImageAnalysis) -> None:
    """מציג את התמונות של חוץ הרכב. תמונות אחרות לא נבדקו, ולכן לא מוצגות."""
    images = [image for image in analysis.images if image.relevant]
    if not images:
        st.markdown("אין במודעה תמונות של חוץ הרכב, ולכן אי אפשר לבדוק בהן נזק.")
        return
    damaged = analysis.condition.damaged_images
    st.markdown(f"{damaged} מתוך {len(images)} תמונות סומנו כפגועות:")
    for image, column in zip(images, st.columns(len(images)), strict=True):
        column.image(str(image.image), caption=IMAGE_LABELS[image.label])
