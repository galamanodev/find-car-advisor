"""מסעות 1 ו-2: ממסך ההעדפות לרשימת הדגמים."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"
MODEL_NAMES = ["טויוטה קורולה", "קיה פיקנטו", "יונדאי טוסון"]


@pytest.fixture
def app():
    return AppTest.from_file(APP_FILE).run()


def click_continue(app):
    app.button(key="continue_from_preferences").click().run()
    assert not app.exception


def shown_models(app):
    return [subheader.value for subheader in app.subheader]


def shown_text(app):
    elements = [*app.title, *app.header, *app.subheader, *app.markdown, *app.caption, *app.info]
    return " ".join(element.value for element in elements)


def test_first_screen_has_text_budget_and_a_checkbox_for_every_tag(app):
    assert len(app.text_area) == 1
    assert len(app.number_input) == 2
    assert [checkbox.label for checkbox in app.checkbox] == [
        "משפחתי",
        "מרווח",
        "קטן",
        "חסכוני",
        "ספורטיבי",
        "לשטח",
        "בטיחותי",
        "אמין",
        "יוקרתי",
        "זול",
    ]


@pytest.mark.parametrize("budget", [-500, 0, 100])
@pytest.mark.parametrize("field", ["budget_min", "budget_max"])
def test_budget_that_is_too_low_stays_on_the_screen_with_a_message(app, field, budget):
    app.text_area(key="text").input("רכב משפחתי")
    app.number_input(key=field).set_value(budget)
    click_continue(app)

    assert "לפחות 1,000" in app.error[0].value
    assert shown_models(app) == []
    assert app.number_input(key=field).value == budget


def test_budget_fields_have_no_limit_of_their_own(app):
    # כשלשדה יש מינימום, הדפדפן לא שולח לנו ערך נמוך ממנו, ואי אפשר להציג הודעה.
    limits = [(field.proto.has_min, field.proto.has_max) for field in app.number_input]
    assert limits == [(False, False), (False, False)]


def test_continue_shows_three_models_with_an_explanation_for_each(app):
    app.text_area(key="text").input("רכב משפחתי")
    click_continue(app)

    assert shown_models(app) == MODEL_NAMES
    for name in MODEL_NAMES:
        assert f"{name} מתאים" in shown_text(app)


def test_every_model_checkbox_says_which_model_it_is(app):
    app.text_area(key="text").input("רכב משפחתי")
    click_continue(app)

    labels = [checkbox.label for checkbox in app.checkbox]
    assert labels == [f"להציג מודעות של {name}" for name in MODEL_NAMES]


def test_models_and_their_order_do_not_depend_on_the_preferences(app):
    app.number_input(key="budget_max").set_value(20000)
    app.checkbox(key="tag_luxury").check()
    click_continue(app)

    assert shown_models(app) == MODEL_NAMES


def test_models_screen_says_what_is_real_and_has_no_percentages(app):
    app.checkbox(key="tag_family").check()
    click_continue(app)

    assert "הדגמים, המודעות וסימון הנזק בתמונות כאן אמיתיים" in shown_text(app)
    assert "%" not in shown_text(app)


def test_empty_form_stays_on_the_screen_with_a_message(app):
    click_continue(app)

    assert "לפחות דבר אחד" in app.error[0].value
    assert shown_models(app) == []
    assert len(app.text_area) == 1


def test_reversed_budget_stays_on_the_screen_with_a_message(app):
    app.number_input(key="budget_min").set_value(90000)
    app.number_input(key="budget_max").set_value(80000)
    click_continue(app)

    assert "התקציב המינימלי גדול מהמקסימלי" in app.error[0].value
    assert shown_models(app) == []


def test_continue_works_after_fixing_the_problem(app):
    click_continue(app)
    app.text_area(key="text").input("רכב קטן")
    click_continue(app)

    assert len(app.error) == 0
    assert shown_models(app) == MODEL_NAMES
