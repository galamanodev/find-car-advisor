"""המסע המלא בממשק, לפי specs/buyer-flow/spec.md של השלד הדק."""

import socket
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from find_car_advisor.data_loading.load import load_records
from find_car_advisor.llm.explanations import MODEL_EXPLANATION
from find_car_advisor.recommendation.recommend import DISCLAIMER
from find_car_advisor.ui.app import NO_BUDGET, NO_MODEL, SOFT_HINT

APP = Path(__file__).resolve().parents[2] / "src" / "find_car_advisor" / "ui" / "app.py"
MODELS, LISTINGS = load_records()


def start() -> AppTest:
    at = AppTest.from_file(str(APP), default_timeout=30)
    at.run()
    assert not at.exception
    return at


def search(at: AppTest, text: str = "", budget: int | None = None, features=()) -> AppTest:
    at.text_area(key="text").input(text)
    if budget is not None:
        at.number_input(key="budget").set_value(budget)
    for i in features:
        at.checkbox(key=f"feature_{i}").check()
    at.button(key="search").click().run()
    assert not at.exception
    return at


def step(at: AppTest) -> str:
    return at.session_state["step"]


def warnings(at: AppTest) -> list[str]:
    return [w.value for w in at.warning]


def to_listings(at: AppTest, model_ids: list[str]) -> AppTest:
    for model_id in model_ids:
        at.checkbox(key=f"model_{model_id}").check()
    at.button(key="show_listings").click().run()
    assert not at.exception
    return at


def to_result(at: AppTest) -> AppTest:
    first = at.session_state["listings"][0]
    at.button(key=f"analyze_{first.id}").click().run()
    assert not at.exception
    return at


# הזנת העדפות


def test_free_text_with_budget_goes_to_models():
    assert step(search(start(), text="עד 80 אלף, משהו למשפחה")) == "models"


def test_params_with_budget_without_text_goes_to_models():
    assert step(search(start(), budget=80000)) == "models"


def test_text_and_params_with_budget_in_one_goes_to_models():
    assert step(search(start(), text="רכב משפחתי לילדים", budget=80000, features=[0])) == "models"


# תקציב הוא המינימום לחיפוש


def test_nothing_entered_stays_and_asks_for_budget():
    at = search(start())
    assert step(at) == "preferences"
    assert NO_BUDGET in warnings(at)


def test_preferences_without_budget_stay_and_ask_for_budget():
    at = search(start(), text="רכב משפחתי וחסכוני", features=[0, 1])
    assert step(at) == "preferences"
    assert NO_BUDGET in warnings(at)


def test_only_budget_shows_soft_hint_on_models_screen():
    at = search(start(), budget=80000)
    assert step(at) == "models"
    assert SOFT_HINT in [i.value for i in at.info]


def test_budget_with_more_details_has_no_soft_hint():
    at = search(start(), text="משהו למשפחה", budget=80000)
    assert SOFT_HINT not in [i.value for i in at.info]


# רשימת דגמים


def test_models_shown_in_rank_order_with_explanation():
    at = search(start(), budget=80000)
    labels = [c.label for c in at.checkbox if c.key.startswith("model_")]
    assert labels == [f"{rank}. {m.display_name}" for rank, m in enumerate(MODELS, start=1)]
    assert [c.value for c in at.caption] == [MODEL_EXPLANATION] * len(MODELS)


def test_models_screen_has_no_percentages():
    at = search(start(), budget=80000)
    texts = [c.label for c in at.checkbox] + [c.value for c in at.caption]
    texts += [m.value for m in at.markdown] + [i.value for i in at.info]
    assert not any("%" in text for text in texts if not text.startswith("<style>"))


# רשימת מודעות


def test_selected_model_shows_only_its_listings():
    chosen = MODELS[0].id
    at = to_listings(search(start(), budget=80000), [chosen])
    assert step(at) == "listings"
    expected = [listing.id for listing in LISTINGS if listing.model_id == chosen]
    assert [listing.id for listing in at.session_state["listings"]] == expected


def test_no_model_selected_stays_and_asks_to_select():
    at = to_listings(search(start(), budget=80000), [])
    assert step(at) == "models"
    assert NO_MODEL in warnings(at)


# ניתוח המודעה והמלצה


def test_analysis_shows_condition_and_damaged_count():
    at = to_result(to_listings(search(start(), budget=80000), [MODELS[0].id]))
    assert step(at) == "result"
    texts = [m.value for m in at.markdown]
    assert "מצב הרכב: תקין" in texts
    assert "תמונות שסומנו כפגועות: 0" in texts


def test_recommendation_shows_score_explanation_and_sentence():
    at = to_result(to_listings(search(start(), budget=80000), [MODELS[0].id]))
    assert at.metric[0].value == "7 מתוך 10"
    assert DISCLAIMER in warnings(at)
    assert DISCLAIMER == (
        "ההמלצה נוצרה על ידי מערכת בינה מלאכותית ועלולה לטעות. "
        "לפני קנייה, מומלץ לבדוק את הרכב במכון."
    )


# חזרה להתחלה


@pytest.mark.parametrize("screens_forward", [0, 1, 2, 3])
def test_new_search_returns_to_empty_preferences(screens_forward):
    at = start()
    if screens_forward >= 1:
        search(at, text="עד 80 אלף", budget=80000, features=[0])
    if screens_forward >= 2:
        to_listings(at, [MODELS[0].id])
    if screens_forward >= 3:
        to_result(at)
    at.button(key="new_search").click().run()
    assert not at.exception
    assert step(at) == "preferences"
    assert at.text_area(key="text").value == ""
    assert at.number_input(key="budget").value is None
    assert not any(at.checkbox(key=f"feature_{i}").value for i in range(4))


# מעבר מלא בתחליפים


def test_full_journey_without_errors():
    at = to_result(to_listings(search(start(), text="עד 80 אלף, למשפחה"), [MODELS[0].id]))
    assert step(at) == "result"
    assert DISCLAIMER in warnings(at)


def test_full_journey_without_network(monkeypatch):
    """חוסם כל חיבור החוצה. חיבור פנימי למחשב עצמו מותר, כי asyncio משתמש בו."""
    real_connect = socket.socket.connect
    outside_attempts = []

    def connect_only_locally(sock, address):
        host = address[0] if isinstance(address, tuple) else address
        if host not in ("127.0.0.1", "::1", "localhost"):
            outside_attempts.append(address)
            raise OSError("חיבורי רשת חסומים בבדיקה הזאת")
        return real_connect(sock, address)

    monkeypatch.setattr(socket.socket, "connect", connect_only_locally)
    at = to_result(to_listings(search(start(), budget=80000), [MODELS[0].id]))
    assert step(at) == "result"
    assert outside_attempts == []
