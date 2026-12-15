"""מה שקורה פעם אחת, כשהאפליקציה עולה: טעינת הנתונים והבנייה מראש."""

from pathlib import Path

import streamlit as st

from src.data_loading.loader import SAMPLE_DATA_DIR, load_data
from src.entities import CarData
from src.prebuild.builder import Build, load_build, save_build

BUILD_DIR = Path(__file__).parents[2] / "build"


@st.cache_resource(show_spinner=False)
def load_app_data() -> tuple[CarData, Build]:
    data = load_data(SAMPLE_DATA_DIR)
    save_build(data, BUILD_DIR)
    return data, load_build(BUILD_DIR)
