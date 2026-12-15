"""מה שהקונה עשה עד עכשיו. נשמר רק עד שהוא מרענן או סוגר את הדף.

Streamlit מוחק את הערך של שדה שלא מוצג במסך, ולכן הבחירות של הקונה נשמרות כאן.
"""

from dataclasses import dataclass, field

import streamlit as st

from src.entities import BuyerRequest, BuyerToListingProfile, ImageAnalysis, Recommendation


@dataclass
class ModelResult:
    """דגם אחד ברשימת הדגמים, עם ההסבר שלו."""

    model_id: str
    explanation: str


@dataclass
class ListingResult:
    """הניתוח וההמלצה על המודעה שהקונה בחר."""

    listing_id: str
    analysis: ImageAnalysis
    recommendation: Recommendation


@dataclass
class Journey:
    screen: str = "preferences"
    request: BuyerRequest = field(default_factory=BuyerRequest)
    listing_profile: BuyerToListingProfile | None = None
    model_results: list[ModelResult] = field(default_factory=list)
    chosen_model_ids: list[str] = field(default_factory=list)
    # הדגמים שלפיהם נמצאו המודעות. אם הקונה שינה את הסימונים, צריך לחפש שוב.
    searched_model_ids: list[str] = field(default_factory=list)
    listing_ids: list[str] = field(default_factory=list)
    result: ListingResult | None = None


def get_journey() -> Journey:
    return st.session_state.setdefault("journey", Journey())


def go_to(journey: Journey, screen: str) -> None:
    journey.screen = screen
    st.rerun()
