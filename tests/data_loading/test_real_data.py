"""בודק את הנתונים האמיתיים שנשמרו בריפו, בתיקייה data/real. בלי אינטרנט."""

import json
from collections import defaultdict

from src.data_loading.build_models import DISPLAY_NAMES, YEARS
from src.data_loading.loader import PHONE, REAL_DATA_DIR, load_data
from src.entities import CarModel


def _real_models() -> list[CarModel]:
    rows = json.loads((REAL_DATA_DIR / "models.json").read_text(encoding="utf-8"))
    return [CarModel(**row) for row in rows]


def _real_listing_rows() -> list[dict]:
    return json.loads((REAL_DATA_DIR / "listings.json").read_text(encoding="utf-8"))


def test_real_models_have_30_models():
    models = _real_models()

    assert len({(model.manufacturer, model.name) for model in models}) == 30


def test_real_models_have_one_record_for_each_model_and_year():
    models = _real_models()

    assert len({model.id for model in models}) == len(models)
    assert len({(model.manufacturer, model.name, model.year) for model in models}) == len(models)
    assert all(model.year in YEARS for model in models)
    assert all(model.estimated_price > 0 for model in models)


def test_real_models_have_the_names_that_buyers_know():
    # השמות של משרד התחבורה, כמו COROLLA, הוחלפו בטבלה DISPLAY_NAMES.
    names = {(model.manufacturer, model.name) for model in _real_models()}

    assert names == {(maker, name) for (maker, _), name in DISPLAY_NAMES.items()}


def test_real_data_loads_and_every_listing_belongs_to_a_model_record():
    # load_data נכשלת אם מודעה שייכת לדגם שלא קיים במאגר.
    data = load_data(REAL_DATA_DIR)

    assert len(data.listings) >= 50
    assert all(listing.images for listing in data.listings)
    assert all(image.is_file() for listing in data.listings for image in listing.images)


def test_each_of_the_10_most_common_models_has_5_listings_from_3_years():
    data = load_data(REAL_DATA_DIR)
    # מאגר הדגמים מסודר מהדגם הנפוץ ביותר.
    top_10 = list(dict.fromkeys((model.manufacturer, model.name) for model in data.models))[:10]
    model_of = {model.id: (model.manufacturer, model.name) for model in data.models}
    years = defaultdict(list)
    for listing in data.listings:
        years[model_of[listing.model_id]].append(listing.year)

    for model in top_10:
        assert len(years[model]) >= 5, model
        assert len(set(years[model])) >= 3, model


def test_every_listing_has_the_year_of_its_model_record_and_a_full_price():
    data = load_data(REAL_DATA_DIR)
    year_of = {model.id: model.year for model in data.models}

    assert [item.id for item in data.listings if item.year != year_of[item.model_id]] == []
    # מחיר נמוך מזה הוא תשלום חודשי של סוחר, ולא מחיר מלא.
    assert [item.id for item in data.listings if item.price < 5000] == []


def test_no_listing_appears_twice():
    rows = _real_listing_rows()

    assert len({row["id"] for row in rows}) == len(rows)
    assert len({row["url"] for row in rows}) == len(rows)


def test_at_least_5_real_listings_show_damage():
    assert sum(row["shows_damage"] for row in _real_listing_rows()) >= 5


def test_no_phone_in_real_listing_texts():
    assert [row["id"] for row in _real_listing_rows() if PHONE.search(row["text"])] == []


def test_every_real_model_has_an_image_with_a_credit():
    # אפיון: קריטריון 13. הרישיון של התמונות דורש לכתוב מי צילם, ולקשר למקור ולרישיון.
    models = load_data(REAL_DATA_DIR).models

    assert [model.id for model in models if model.image is None] == []
    assert all(model.image.file.is_file() for model in models)
    assert all(model.image.author and model.image.license for model in models)
    for model in models:
        assert model.image.source.startswith("https://commons.wikimedia.org/wiki/File:")
        assert model.image.license_url.startswith("http")
    assert len({model.image.file for model in models}) == 30
