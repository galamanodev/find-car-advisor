"""מסעות 1 עד 5 על הנתונים האמיתיים, data/real. אפיון: קריטריון 9."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.data_loading.loader import REAL_DATA_DIR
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

    # לכל דגם יש תמונה, ומתחתיה מי צילם ומה הרישיון.
    assert len(app.image) == 3
    credits = [caption.value for caption in app.caption if caption.value.startswith("צילום: ")]
    assert len(credits) == 3
    for credit in credits:
        assert "](https://commons.wikimedia.org/wiki/File:" in credit
        assert "](https://creativecommons.org/licenses/" in credit

    for box in app.checkbox:
        box.check()
    click(app, "continue_from_models")
    analyze_buttons = [button.key for button in app.button if button.key.startswith("analyze_")]
    assert len(analyze_buttons) >= 3

    for key in analyze_buttons:
        click(app, key)
        assert len(app.image) >= 1
        assert len(app.metric) == 1
        click(app, "back_from_recommendation")
