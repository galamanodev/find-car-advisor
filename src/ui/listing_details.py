"""פרטי מודעה אחת, כמו שהם מוצגים גם ברשימת המודעות וגם במסך ההמלצה."""

import streamlit as st

from src.entities import CarModel, Listing


def show_listing_details(listing: Listing, model: CarModel) -> None:
    st.subheader(f"{model.full_name}, {listing.price:,} ₪")
    st.caption(listing_caption(listing))
    # המוכר כתב את הטקסט. st.text לא הופך אותו לקישורים או לתמונות, ו-st.markdown כן.
    st.text(listing.text)


def listing_caption(listing: Listing) -> str:
    """שנה, קילומטראז', יד ואזור. בחלק מהמודעות אין אזור."""
    details = [f"שנת {listing.year}", f"{listing.mileage_km:,} ק״מ", f"יד {listing.hand}", listing.area]
    return ", ".join(filter(None, details))
