import json
from collections import Counter

import pytest

from src.data_loading.loader import SAMPLE_DATA_DIR, load_data, remove_phones


def test_sample_data_has_three_models_with_an_estimated_price():
    data = load_data(SAMPLE_DATA_DIR)

    assert len({model.id for model in data.models}) == 3
    assert all(model.estimated_price > 0 for model in data.models)


def test_sample_data_has_two_listings_for_each_model():
    data = load_data(SAMPLE_DATA_DIR)

    assert len({listing.id for listing in data.listings}) == 6
    listings_per_model = Counter(listing.model_id for listing in data.listings)
    assert listings_per_model == {model.id: 2 for model in data.models}


def test_every_sample_listing_has_at_least_two_existing_images():
    data = load_data(SAMPLE_DATA_DIR)

    for listing in data.listings:
        assert len(listing.images) >= 2
        assert all(image.is_file() for image in listing.images)


def test_sample_listings_have_damaged_cars_and_clean_cars():
    # שם הקובץ אומר מה יש בתמונה באמת. ראו data/sample/images/SOURCES.md.
    data = load_data(SAMPLE_DATA_DIR)

    def damaged(listing):
        return any("clean" not in image.name for image in listing.images)

    assert any(damaged(listing) for listing in data.listings)
    assert not all(damaged(listing) for listing in data.listings)
    assert {image.suffix for listing in data.listings for image in listing.images} == {".jpg"}


def test_listing_of_an_unknown_model_is_rejected(tmp_path):
    listings = json.loads((SAMPLE_DATA_DIR / "listings.json").read_text(encoding="utf-8"))
    listings[0]["model_id"] = "no-such-model"
    (tmp_path / "listings.json").write_text(json.dumps(listings), encoding="utf-8")
    models = (SAMPLE_DATA_DIR / "models.json").read_text(encoding="utf-8")
    (tmp_path / "models.json").write_text(models, encoding="utf-8")

    with pytest.raises(ValueError, match="no-such-model"):
        load_data(tmp_path)


@pytest.mark.parametrize(
    "phone",
    [
        "050-1234567",
        "0501234567",
        "052 123 4567",
        "+972-52-1234567",
        "03-1234567",
        "054-123-4567",
        "050.1234567",
        "050 - 1234567",
        "050–1234567",
        "(050)1234567",
        "050-12-34-567",
        "050-123-45-67",
        "050-1234-567",
        "972501234567",
        "972-50-1234567",
        "1-700-123-456",
        "1-800-123-456",
        "*1234",
        "1234*",
        "1700123456",
        "1-800-12-34-56",
        "050/1234567",
        "+972 (0)50-1234567",
    ],
)
def test_phone_in_seller_text_is_removed(phone):
    assert remove_phones(f"להתקשר {phone} בערב") == "להתקשר [הוסר] בערב"


def test_phone_that_touches_a_word_or_a_link_is_removed():
    assert remove_phones("טל050-1234567") == "טל[הוסר]"
    assert remove_phones("0501234567שמעון") == "[הוסר]שמעון"
    assert remove_phones("wa.me/972501234567") == "wa.me/[הוסר]"


@pytest.mark.parametrize(
    "text",
    [
        "150,000 ק״מ, מחיר 45,900, קוד פניה: TRL76765902",
        "טסט עד 04/2027 120 אלף ק״מ",
        "טסט עד 04.2027 120 אלף ק״מ",
        "מנוע 1800 135 000 ק״מ",
        "*2022 *יד 2",
        "שנת 2022* יד 2",
        "מחיר 45,900* סופי",
        "טסט עד 05/2027 120 אלף ק״מ",
        "יד 02 135 אלף",
    ],
)
def test_numbers_that_are_not_phones_stay(text):
    assert remove_phones(text) == text


def test_phone_in_seller_text_is_removed_when_the_data_is_loaded(tmp_path):
    listings = json.loads((SAMPLE_DATA_DIR / "listings.json").read_text(encoding="utf-8"))
    listings[0]["text"] = "מחיר סופי 050-1234567"
    (tmp_path / "listings.json").write_text(json.dumps(listings), encoding="utf-8")
    models = (SAMPLE_DATA_DIR / "models.json").read_text(encoding="utf-8")
    (tmp_path / "models.json").write_text(models, encoding="utf-8")

    data = load_data(tmp_path)

    assert data.listings[0].text == "מחיר סופי [הוסר]"


def test_model_gets_its_image_and_credit_and_a_model_without_one_has_no_image(tmp_path):
    for name in ("models.json", "listings.json"):
        text = (SAMPLE_DATA_DIR / name).read_text(encoding="utf-8")
        (tmp_path / name).write_text(text, encoding="utf-8")
    corolla_image = {
        "manufacturer": "טויוטה",
        "name": "קורולה",
        "file": "model_images/toyota-corolla.jpg",
        "author": "Dana",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
        "source": "https://commons.wikimedia.org/wiki/File:Corolla.jpg",
    }
    (tmp_path / "model_images.json").write_text(json.dumps([corolla_image]), encoding="utf-8")

    corolla, picanto, _ = load_data(tmp_path).models

    assert corolla.image.file == tmp_path / "model_images/toyota-corolla.jpg"
    assert corolla.image.author == "Dana"
    assert picanto.image is None
