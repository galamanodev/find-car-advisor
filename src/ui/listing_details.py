"""פרטי מודעה אחת, כמו שהם מוצגים גם ברשימת המודעות וגם במסך ההמלצה."""

import streamlit as st

from src.entities import CarModel, Listing


def show_listing_details(listing: Listing, model: CarModel) -> None:
    st.subheader(f"{model.manufacturer} {model.name}, {listing.price:,} ₪")
    st.caption(f"שנת {listing.year}, {listing.mileage_km:,} ק״מ, יד {listing.hand}, {listing.area}")
    # המוכר כתב את הטקסט. st.text לא הופך אותו לקישורים או לתמונות, ו-st.markdown כן.
    st.text(listing.text)
