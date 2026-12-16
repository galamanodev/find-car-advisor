from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"


def test_app_opens_with_a_title():
    app = AppTest.from_file(APP_FILE).run()

    assert not app.exception
    assert len(app.title) == 1


def test_app_says_the_data_is_sample_data():
    app = AppTest.from_file(APP_FILE).run()

    notices = " ".join(notice.value for notice in app.info)
    assert "נתוני דוגמה" in notices
    assert "ההמלצה לא אמיתית" in notices
