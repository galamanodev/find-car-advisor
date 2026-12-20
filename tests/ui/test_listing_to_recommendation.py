"""מסעות 4 ו-5: מרשימת המודעות למסך ההמלצה."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.entities import ImageResult
from src.image_analysis.analysis import analyze_images
from src.ui.recommendation import ANALYSIS_FAILED, HEATMAP_CAPTION

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"
COROLLA = "toyota-corolla-2019"
PICANTO = "kia-picanto-2018"


@pytest.fixture
def app():
    """האפליקציה במסך המודעות של קורולה ושל פיקנטו."""
    app = AppTest.from_file(APP_FILE).run()
    app.text_area(key="text").input("רכב משפחתי")
    click(app, "continue")
    app.checkbox(key=f"model_{COROLLA}").check()
    app.checkbox(key=f"model_{PICANTO}").check()
    click(app, "continue")
    return app


def click(app, button):
    """לוחץ על הכפתור שהמפתח שלו מתחיל ב-button, למשל "back"."""
    next(item for item in app.button if item.key.startswith(button)).click().run()
    assert not app.exception


def shown_text(app):
    texts = [*app.header, *app.subheader, *app.caption, *app.text, *app.markdown, *app.info]
    return " ".join(element.value for element in [*texts, *app.warning])


def saved_result(app):
    return app.session_state["journey"].result


def test_every_listing_has_an_analyze_button(app):
    assert [button.key for button in app.button] == [
        "analyze_corolla-1",
        "analyze_corolla-2",
        "analyze_picanto-1",
        "analyze_picanto-2",
        "back_from_listings",
    ]


def test_recommendation_is_about_the_listing_that_was_clicked(app):
    click(app, "analyze_picanto-2")

    shown = shown_text(app)
    assert "קיה פיקנטו" in shown
    assert "38,500" in shown
    assert "95,000" in shown
    assert "שנת 2018" in shown
    assert "יד 3" in shown
    assert "דרום" in shown
    assert "נוסעת מצוין, טסט לחצי שנה." in shown
    assert "קורולה" not in shown


def test_seller_text_is_shown_as_plain_text_without_links_or_images(app):
    # המוכר כותב את הטקסט, ולכן אסור שהוא ייהפך לקישור או לתמונה בתוך האפליקציה.
    seller_text = "נוסעת מצוין, טסט לחצי שנה."
    click(app, "analyze_picanto-2")

    assert seller_text in [text.value for text in app.text]
    assert seller_text not in [markdown.value for markdown in app.markdown]


def test_recommendation_shows_one_score_explanation_images_and_the_fixed_sentence(app):
    click(app, "analyze_corolla-1")

    shown = shown_text(app)
    assert len(app.metric) == 1
    assert "מתוך 10" in app.metric[0].value
    assert "למה לקנות" in shown
    assert "את הסימון עשה מודל שמזהה נזק בתמונות" in shown
    assert "1 מתוך 3 תמונות סומנו כפגועות" in shown
    assert len(app.image) == 4  # שלוש תמונות, ומפת חום לתמונה הפגועה
    assert "עלולה לטעות" in shown
    assert "הדגמים, המודעות וסימון הנזק בתמונות כאן אמיתיים" in shown


def test_recommendation_shows_the_images_of_the_listing_with_their_labels(app):
    click(app, "analyze_corolla-1")

    images = [image.proto.imgs[0] for image in app.image]
    assert [image.caption for image in images] == ["פגוע", HEATMAP_CAPTION, "תקין", "תקין"]
    assert len({image.url for image in images}) == 4


def test_only_a_damaged_image_gets_a_heatmap(app):
    click(app, "analyze_picanto-2")

    captions = [image.proto.imgs[0].caption for image in app.image]
    assert captions.count(HEATMAP_CAPTION) == 1
    assert captions.index(HEATMAP_CAPTION) == captions.index("פגוע") + 1


def test_failed_classifier_shows_a_strong_warning_next_to_the_score(app, monkeypatch):
    monkeypatch.setattr("src.ui.listings.load_app_classifier", lambda: None)
    click(app, "analyze_corolla-1")

    assert len(app.metric) == 1
    assert [error.value for error in app.error] == [ANALYSIS_FAILED]
    assert len(app.image) == 0


def test_listing_without_readable_images_shows_the_same_warning(app, monkeypatch):
    monkeypatch.setattr(
        "src.ui.listings.analyze_images",
        lambda images, *args: analyze_images([Path("missing.jpg")], *args),
    )
    click(app, "analyze_corolla-1")

    assert [error.value for error in app.error] == [ANALYSIS_FAILED]


def test_some_unreadable_images_are_counted(app, monkeypatch):
    monkeypatch.setattr(
        "src.ui.listings.analyze_images",
        lambda images, *args: analyze_images([*images, Path("missing.jpg")], *args),
    )
    click(app, "analyze_corolla-1")

    assert "1 מתוך 4 תמונות לא נותחו" in shown_text(app)
    assert "1 מתוך 3 תמונות סומנו כפגועות" in shown_text(app)
    assert not app.error


def test_when_every_image_was_analyzed_there_is_no_failure_notice(app):
    click(app, "analyze_corolla-1")

    assert not app.error
    assert "לא נותחו" not in shown_text(app)


def test_irrelevant_image_is_not_shown_and_not_counted(app, monkeypatch):
    def analyze_with_irrelevant_last_image(images, *args):
        analysis = analyze_images(images, *args)
        analysis.images[-1] = ImageResult(image=images[-1], relevant=False)
        return analysis

    monkeypatch.setattr("src.ui.listings.analyze_images", analyze_with_irrelevant_last_image)
    click(app, "analyze_corolla-1")

    assert len(app.image) == 3  # שתי תמונות, ומפת חום לתמונה הפגועה
    assert "1 מתוך 2 תמונות סומנו כפגועות" in shown_text(app)


def test_listing_without_images_still_gets_a_recommendation(app, monkeypatch):
    monkeypatch.setattr(
        "src.ui.listings.analyze_images", lambda images, *args: analyze_images([], *args)
    )
    click(app, "analyze_corolla-1")

    assert len(app.image) == 0
    assert [error.value for error in app.error] == [ANALYSIS_FAILED]
    assert len(app.metric) == 1
    assert [button.key for button in app.button] == ["back_from_recommendation"]


def test_analyzing_another_listing_replaces_the_recommendation(app):
    click(app, "analyze_corolla-1")
    click(app, "back")
    click(app, "analyze_picanto-2")

    assert saved_result(app).listing_id == "picanto-2"
    assert "קיה פיקנטו" in shown_text(app)
    assert "קורולה" not in shown_text(app)


def test_back_from_recommendation_returns_to_the_same_listings(app):
    click(app, "analyze_corolla-1")
    click(app, "back")

    assert "analyze_picanto-2" in [button.key for button in app.button]


def test_going_back_without_changes_keeps_the_recommendation(app):
    click(app, "analyze_corolla-1")
    before = saved_result(app)
    click(app, "back")
    click(app, "back")
    click(app, "continue")
    click(app, "analyze_corolla-1")

    assert saved_result(app) is before


def test_changing_the_chosen_models_clears_the_recommendation(app):
    click(app, "analyze_corolla-1")
    click(app, "back")
    click(app, "back")
    app.checkbox(key=f"model_{PICANTO}").uncheck()
    click(app, "continue")

    assert saved_result(app) is None


def test_changing_the_preferences_clears_the_recommendation(app):
    click(app, "analyze_corolla-1")
    click(app, "back")
    click(app, "back")
    click(app, "back")
    app.text_area(key="text").input("רכב ספורטיבי")
    click(app, "continue")

    assert saved_result(app) is None


def test_buttons_of_different_screens_have_different_keys():
    # Streamlit מזהה כפתור לפי המפתח שלו. מפתח זהה בשני מסכים גורם ללחיצה כפולה
    # להיחשב גם כלחיצה במסך הבא.
    app = AppTest.from_file(APP_FILE).run()
    app.text_area(key="text").input("רכב משפחתי")
    keys = [button.key for button in app.button]
    click(app, "continue")
    keys += [button.key for button in app.button]
    app.checkbox(key=f"model_{COROLLA}").check()
    click(app, "continue")
    keys += [button.key for button in app.button]
    click(app, "analyze_corolla-1")
    keys += [button.key for button in app.button]

    assert len(keys) == len(set(keys))


def test_failure_warning_appears_right_before_the_score(app, monkeypatch):
    monkeypatch.setattr("src.ui.listings.load_app_classifier", lambda: None)
    click(app, "analyze_corolla-1")

    kinds = [type(element).__name__ for element in app.main.children.values()]
    assert kinds[kinds.index("Error") + 1] == "Metric"
