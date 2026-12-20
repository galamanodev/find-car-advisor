"""מסעות 1 עד 5 על הנתונים האמיתיים, data/real. אפיון: קריטריון 9."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.data_loading.loader import REAL_DATA_DIR, load_data
from src.ui import startup

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"


def test_app_loads_the_real_data_by_default(app_data_dir):
    assert app_data_dir == REAL_DATA_DIR


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setattr(startup, "DATA_DIR", REAL_DATA_DIR)
    startup.load_app_data.clear()
    return AppTest.from_file(APP_FILE, default_timeout=30).run()


def click(app, key):
    app.button(key=key).click().run()
    assert not app.exception


def test_buyer_gets_a_recommendation_for_a_real_listing_of_each_model(app):
    app.text_area(key="text").input("רכב לכל המשפחה")
    click(app, "continue_from_preferences")

    assert [title.value for title in app.subheader] == ["טויוטה קורולה", "קיה פיקנטו", "קיה ספורטז'"]

    # לכל דגם יש תמונה, ומתחתיה מי צילם ומה הרישיון, עם קישורים.
    data = load_data(REAL_DATA_DIR)
    image_of = {model.full_name: model.image for model in data.models}
    images = [image_of[title.value] for title in app.subheader]
    assert len(app.image) == 3
    assert [caption.value for caption in app.caption if caption.value.startswith("צילום: ")] == [
        f"צילום: [{image.author}]({image.source}), [{image.license}]({image.license_url})" for image in images
    ]

    for box in app.checkbox:
        box.check()
    click(app, "continue_from_models")
    analyze_buttons = [button.key for button in app.button if button.key.startswith("analyze_")]
    assert len(analyze_buttons) >= 3

    images_of = {listing.id: listing.images for listing in data.listings}
    for key in analyze_buttons:
        click(app, key)
        # כל התמונות של המודעה מוצגות, ולא רק השורה הראשונה.
        assert len(app.image) == len(images_of[key.removeprefix("analyze_")])
        assert len(app.metric) == 1
        click(app, "back_from_recommendation")
