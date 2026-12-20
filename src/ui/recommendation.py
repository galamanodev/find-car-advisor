"""מסך ההמלצה (מסע 5)."""

import streamlit as st

from src.entities import ImageAnalysis
from src.ui.journey import Journey, go_to
from src.ui.listing_details import show_listing_details
from src.ui.startup import load_app_data

IMAGE_LABELS = {"damaged": "פגוע", "clean": "תקין"}
IMAGES_IN_ROW = 3
EXAMPLE_NOTICE = "דוגמה בלבד: הסימון של התמונות קבוע מראש, ולא אומר כלום על הרכב הזה."


def show_recommendation(journey: Journey) -> None:
    app_data = load_app_data()
    result = journey.result
    listing = app_data.listings[result.listing_id]
    model = app_data.models[listing.model_id]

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
    # בלי זה נראה שמצאנו נזק ברכב אמיתי. יורד בפיצ'ר 8, ניתוח תמונות.
    st.caption(EXAMPLE_NOTICE)
    damaged = analysis.condition.damaged_images
    st.markdown(f"{damaged} מתוך {len(images)} תמונות סומנו כפגועות:")
    # מודעה אמיתית יכולה להכיל יותר מ-10 תמונות. בשורה אחת הן קטנות מדי.
    for start in range(0, len(images), IMAGES_IN_ROW):
        row = images[start : start + IMAGES_IN_ROW]
        for image, column in zip(row, st.columns(IMAGES_IN_ROW), strict=False):
            column.image(str(image.image), caption=IMAGE_LABELS[image.label])
