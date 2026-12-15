"""מסך המודעות (מסע 3)."""

import streamlit as st

from src.ui.journey import Journey, go_to
from src.ui.startup import load_app_data


def show_listings(journey: Journey) -> None:
    data, _ = load_app_data()
    models = {model.id: model for model in data.models}
    listings = {listing.id: listing for listing in data.listings}

    st.header("המודעות שמתאימות לך")
    for listing_id in journey.listing_ids:
        listing = listings[listing_id]
        model = models[listing.model_id]
        with st.container(border=True):
            st.subheader(f"{model.manufacturer} {model.name}, {listing.price:,} ₪")
            st.caption(
                f"שנת {listing.year}, {listing.mileage_km:,} ק״מ, יד {listing.hand}, {listing.area}"
            )
            st.markdown(listing.text)

    if st.button("חזרה", key="back"):
        go_to(journey, "models")
