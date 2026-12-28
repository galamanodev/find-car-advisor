"""מסעות 2 ו-3: סימון הדגמים, המעבר לרשימת המודעות, וכפתור "חזרה"."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.data_loading.loader import SAMPLE_DATA_DIR, load_data
from src.listing_search.search import search_listings

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"
COROLLA = "toyota-corolla-2019"
PICANTO = "kia-picanto-2018"
TUCSON = "hyundai-tucson-2020"


@pytest.fixture
def app():
    """האפליקציה במסך הדגמים, אחרי שהקונה כתב טקסט."""
    app = AppTest.from_file(APP_FILE).run()
    app.text_area(key="text").input("רכב משפחתי")
    click(app, "continue")
    return app


def click(app, button):
    """לוחץ על הכפתור שהמפתח שלו מתחיל ב-button, למשל "back"."""
    next(item for item in app.button if item.key.startswith(button)).click().run()
    assert not app.exception


def check_models(app, *model_ids):
    for model_id in model_ids:
        app.checkbox(key=f"model_{model_id}").check().run()


def checked_models(app):
    return [
        model_id
        for model_id in (COROLLA, PICANTO, TUCSON)
        if app.checkbox(key=f"model_{model_id}").value
    ]


def shown_listings(app):
    """מזהי המודעות שמוצגות, לפי הטקסט שלהן."""
    shown = {text.value for text in app.text}
    return [item.id for item in load_data(SAMPLE_DATA_DIR).listings if item.text in shown]


def test_shows_all_listings_of_the_chosen_models_and_only_them(app):
    check_models(app, COROLLA, TUCSON)
    click(app, "continue")

    assert shown_listings(app) == ["corolla-1", "corolla-2", "tucson-1", "tucson-2"]


def test_listings_screen_says_what_is_real_and_has_no_percentages(app):
    check_models(app, PICANTO)
    click(app, "continue")

    texts = [*app.header, *app.subheader, *app.caption, *app.text, *app.info]
    shown = " ".join(element.value for element in texts)
    assert "הדגמים, המודעות וסימון הנזק בתמונות כאן אמיתיים" in shown
    assert "%" not in shown


def test_without_a_chosen_model_stays_on_the_screen_with_a_message(app):
    click(app, "continue")

    assert "לפחות דגם אחד" in app.error[0].value
    assert shown_listings(app) == []
    assert checked_models(app) == []


def test_first_screen_has_no_back_button():
    app = AppTest.from_file(APP_FILE).run()

    assert [button.key for button in app.button] == ["continue_from_preferences"]


def test_back_from_models_keeps_what_the_buyer_filled():
    app = AppTest.from_file(APP_FILE).run()
    app.text_area(key="text").input("רכב משפחתי")
    app.number_input(key="budget_min").set_value(50000)
    app.number_input(key="budget_max").set_value(90000)
    app.checkbox(key="tag_family").check()
    click(app, "continue")
    click(app, "back")

    assert app.text_area(key="text").value == "רכב משפחתי"
    assert app.number_input(key="budget_min").value == 50000
    assert app.number_input(key="budget_max").value == 90000
    assert app.checkbox(key="tag_family").value is True
    assert app.checkbox(key="tag_cheap").value is False


def test_budget_can_be_cleared_after_going_back(app):
    click(app, "back")
    app.number_input(key="budget_max").set_value(50000)
    click(app, "continue")
    click(app, "back")
    app.number_input(key="budget_max").set_value(None)
    click(app, "continue")
    click(app, "back")

    assert app.number_input(key="budget_max").value is None


def test_wrong_budget_after_going_back_does_not_bring_back_the_old_one(app):
    click(app, "back")
    app.number_input(key="budget_max").set_value(50000)
    click(app, "continue")
    click(app, "back")
    app.number_input(key="budget_max").set_value(0)
    click(app, "continue")

    assert "לפחות 1,000" in app.error[0].value
    assert app.number_input(key="budget_max").value == 0


def test_back_from_listings_keeps_the_chosen_models(app):
    check_models(app, PICANTO)
    click(app, "continue")
    click(app, "back")

    assert checked_models(app) == [PICANTO]


def test_models_chosen_before_going_back_stay_chosen(app):
    check_models(app, PICANTO)
    click(app, "back")
    click(app, "continue")

    assert checked_models(app) == [PICANTO]


def test_going_back_to_the_start_without_changes_keeps_the_chosen_models(app):
    check_models(app, COROLLA, PICANTO)
    click(app, "continue")
    click(app, "back")
    click(app, "back")
    click(app, "continue")

    assert checked_models(app) == [COROLLA, PICANTO]


def test_changing_the_preferences_clears_the_chosen_models(app):
    check_models(app, PICANTO)
    click(app, "continue")
    click(app, "back")
    click(app, "back")
    app.text_area(key="text").input("רכב ספורטיבי")
    click(app, "continue")

    assert checked_models(app) == []


def test_changing_only_the_budget_clears_the_chosen_models(app):
    check_models(app, PICANTO)
    click(app, "back")
    app.number_input(key="budget_max").set_value(70000)
    click(app, "continue")

    assert checked_models(app) == []


def test_changing_only_a_tag_clears_the_chosen_models(app):
    check_models(app, PICANTO)
    click(app, "back")
    app.checkbox(key="tag_cheap").check()
    click(app, "continue")

    assert checked_models(app) == []


def test_changing_the_preferences_searches_again_for_the_same_models(app, monkeypatch):
    searches = []

    def recording_search(profile, model_ids, listing_index):
        searches.append(model_ids)
        return search_listings(profile, model_ids, listing_index)

    monkeypatch.setattr("src.ui.models.search_listings", recording_search)
    check_models(app, PICANTO)
    click(app, "continue")
    click(app, "back")
    click(app, "back")
    app.text_area(key="text").input("רכב ספורטיבי")
    click(app, "continue")
    check_models(app, PICANTO)
    click(app, "continue")

    assert searches == [[PICANTO], [PICANTO]]


def test_changing_the_chosen_models_updates_the_listings(app):
    check_models(app, PICANTO)
    click(app, "continue")
    click(app, "back")
    app.checkbox(key=f"model_{PICANTO}").uncheck()
    check_models(app, TUCSON)
    click(app, "continue")

    assert shown_listings(app) == ["tucson-1", "tucson-2"]
