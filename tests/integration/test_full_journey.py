"""מסעות 1 עד 5 מההתחלה ועד הסוף, והחיבורים בין הרכיבים.

הרכיבים עצמם רצים כרגיל. הבדיקה רק רושמת מה כל אחד קיבל ומה הוא החזיר,
ומוודאת שכל רכיב קיבל בדיוק את מה שהרכיב שלפניו החזיר.
"""

import importlib
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.recommendation.recommendation import DISCLAIMER

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"
TUCSON = "hyundai-tucson-2020"


class Recorder:
    """עוטף פעולה של רכיב, ורושם את הקריאה האחרונה אליה."""

    def __init__(self, monkeypatch, module_name, function_name):
        module = importlib.import_module(module_name)
        self._function = getattr(module, function_name)
        self.args = None
        self.returned = None
        monkeypatch.setattr(module, function_name, self)

    def __call__(self, *args):
        self.args = args
        self.returned = self._function(*args)
        return self.returned


def test_buyer_goes_from_preferences_to_a_recommendation(monkeypatch):
    model_profile = Recorder(monkeypatch, "src.ui.preferences", "build_buyer_to_model_profile")
    listing_profile = Recorder(monkeypatch, "src.ui.preferences", "build_buyer_to_listing_profile")
    model_search = Recorder(monkeypatch, "src.ui.preferences", "search_models")
    listing_search = Recorder(monkeypatch, "src.ui.models", "search_listings")
    image_analysis = Recorder(monkeypatch, "src.ui.listings", "analyze_images")
    recommendation = Recorder(monkeypatch, "src.ui.listings", "recommend")
    app = AppTest.from_file(APP_FILE).run()

    # מסע 1: הקונה ממלא העדפות, והן מגיעות למודלי השפה.
    app.text_area(key="text").input("רכב לכל המשפחה")
    app.number_input(key="budget_min").set_value(60000)
    app.number_input(key="budget_max").set_value(120000)
    app.checkbox(key="tag_family").check()
    app.checkbox(key="tag_safe").check()
    app.button(key="continue_from_preferences").click().run()
    for profile in (model_profile, listing_profile):
        request = profile.args[0]
        assert request.text == "רכב לכל המשפחה"
        assert (request.budget_min, request.budget_max) == (60000, 120000)
        assert request.tags == ["family", "safe"]

    # מסע 2: הפרופיל והטקסט מגיעים לחיפוש הדגמים, והדגמים שחזרו מוצגים.
    assert model_search.args[0] is model_profile.returned
    assert model_search.args[1] == "רכב לכל המשפחה"
    assert [checkbox.key for checkbox in app.checkbox] == [
        f"model_{model_id}" for model_id in model_search.returned
    ]

    # מסע 3: הפרופיל והדגמים שנבחרו מגיעים לחיפוש המודעות, והמודעות שחזרו מוצגות.
    app.checkbox(key=f"model_{TUCSON}").check()
    app.button(key="continue_from_models").click().run()
    assert listing_search.args[0] is listing_profile.returned
    assert listing_search.args[1] == [TUCSON]
    assert [button.key for button in app.button] == [
        *(f"analyze_{listing_id}" for listing_id in listing_search.returned),
        "back_from_listings",
    ]

    # מסע 4: התמונות של המודעה שנבחרה מגיעות לניתוח התמונות.
    app.button(key="analyze_tucson-2").click().run()
    assert [image.name for image in image_analysis.args[0]] == [
        "side-dented.svg",
        "side.svg",
        "back.svg",
    ]

    # מסע 5: מצב הרכב ושני הפרופילים מגיעים להמלצה, וההמלצה מוצגת.
    assert recommendation.args[0] is image_analysis.returned.condition
    assert recommendation.args[1] is listing_profile.returned
    assert recommendation.args[2].listing_id == "tucson-2"
    assert app.metric[0].value == f"{recommendation.returned.score} מתוך 10"
    assert recommendation.returned.explanation in [markdown.value for markdown in app.markdown]
    assert [warning.value for warning in app.warning] == [DISCLAIMER]
    assert not app.exception
