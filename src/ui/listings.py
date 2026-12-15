"""מסך המודעות (מסע 3), והלחיצה שמנתחת מודעה (מסע 4)."""

import streamlit as st

from src.entities import Listing
from src.image_analysis.analysis import analyze_images
from src.recommendation.recommendation import recommend
from src.ui.journey import Journey, ListingResult, go_to
from src.ui.listing_details import show_listing_details
from src.ui.startup import load_app_data


def show_listings(journey: Journey) -> None:
    data, _ = load_app_data()
    models = {model.id: model for model in data.models}
    listings = {listing.id: listing for listing in data.listings}

    st.header("המודעות שמתאימות לך")
    for listing_id in journey.listing_ids:
        listing = listings[listing_id]
        with st.container(border=True):
            show_listing_details(listing, models[listing.model_id])
            if st.button("נתח את המודעה", key=f"analyze_{listing_id}"):
                # אם הקונה חזר אחורה ובחר שוב את אותה מודעה, אין צורך לנתח אותה מחדש.
                if journey.result is None or journey.result.listing_id != listing_id:
                    journey.result = _analyze_listing(journey, listing)
                go_to(journey, "recommendation")

    if st.button("חזרה", key="back_from_listings"):
        go_to(journey, "models")


def _analyze_listing(journey: Journey, listing: Listing) -> ListingResult:
    _, build = load_app_data()
    listing_profiles = {profile.listing_id: profile for profile in build.listing_profiles}
    analysis = analyze_images(listing.images)
    recommendation = recommend(
        analysis.condition, journey.listing_profile, listing_profiles[listing.id]
    )
    return ListingResult(listing.id, analysis, recommendation)
