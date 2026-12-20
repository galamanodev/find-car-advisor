"""מה שקורה פעם אחת, כשהאפליקציה עולה: טעינת הנתונים והבנייה מראש."""

from dataclasses import dataclass
from pathlib import Path

import streamlit as st

from src.data_loading.loader import REAL_DATA_DIR, load_data
from src.entities import CarModel, Listing, ListingProfile, ModelProfile
from src.prebuild.builder import load_build, save_build

DATA_DIR = REAL_DATA_DIR
BUILD_DIR = Path(__file__).parents[2] / "build"


@dataclass
class AppData:
    """הרשומות, הפרופילים והאינדקסים. הרשומות והפרופילים מסודרים לפי המזהה שלהם."""

    models: dict[str, CarModel]
    listings: dict[str, Listing]
    model_profiles: dict[str, ModelProfile]
    listing_profiles: dict[str, ListingProfile]
    model_index: list[str]
    listing_index: dict[str, list[str]]


@st.cache_resource(show_spinner=False)
def load_app_data() -> AppData:
    data = load_data(DATA_DIR)
    save_build(data, BUILD_DIR)
    build = load_build(BUILD_DIR)
    return AppData(
        models={model.id: model for model in data.models},
        listings={listing.id: listing for listing in data.listings},
        model_profiles={profile.model_id: profile for profile in build.model_profiles},
        listing_profiles={profile.listing_id: profile for profile in build.listing_profiles},
        model_index=build.model_index,
        listing_index=build.listing_index,
    )
