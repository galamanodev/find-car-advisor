"""מה שקורה פעם אחת, כשהאפליקציה עולה: טעינת הנתונים, הבנייה מראש ומסווג הנזק."""

import logging
import os
from dataclasses import dataclass
from pathlib import Path

import streamlit as st

from src.data_loading.loader import REAL_DATA_DIR, load_data
from src.entities import CarModel, Listing, ListingProfile, ModelProfile
from src.image_analysis.classifier import DamageClassifier, load_classifier
from src.prebuild.builder import load_build, save_build

DATA_DIR = REAL_DATA_DIR
PROJECT_DIR = Path(__file__).parents[2]
BUILD_DIR = PROJECT_DIR / "build"
HEATMAP_DIR = BUILD_DIR / "heatmaps"

logger = logging.getLogger(__name__)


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


def load_app_classifier() -> DamageClassifier | None:
    """מסווג הנזק, או None אם הוא לא נטען. האפליקציה ממשיכה לעבוד, והמסך מזהיר את הקונה.

    טעינה שנכשלה לא נשמרת: הניתוח הבא מנסה שוב. כך תקלה רגעית לא משביתה את המסווג
    עד שמפעילים את האפליקציה מחדש.
    """
    try:
        return cached_classifier()
    except Exception:
        logger.exception("מסווג הנזק לא נטען")
        return None


@st.cache_resource(show_spinner=False)
def cached_classifier() -> DamageClassifier:
    """המודל נטען פעם אחת לכל הקונים. Streamlit לא שומר במטמון פונקציה שזרקה שגיאה."""
    return load_classifier(_hf_token())


def _hf_token() -> str | None:
    """המפתח של Hugging Face. בשירות האירוח הוא מגיע מהסודות, ובמחשב מהקובץ .env."""
    if os.environ.get("HF_TOKEN"):
        return os.environ["HF_TOKEN"]
    env_file = PROJECT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, _, value = line.partition("=")
            value = value.strip().strip("\"'")
            if name.strip() == "HF_TOKEN" and value:
                return value
    return None
