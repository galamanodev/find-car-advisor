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


def test_first_image_of_every_sample_listing_is_the_dented_car():
    # ניתוח התמונות של השלד הדק מסמן תמיד את התמונה הראשונה כפגועה.
    data = load_data(SAMPLE_DATA_DIR)

    assert {listing.images[0].name for listing in data.listings} == {"side-dented.svg"}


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
    ["050-1234567", "0501234567", "052 123 4567", "+972-52-1234567", "03-1234567", "054-123-4567"],
)
def test_phone_in_seller_text_is_removed(phone):
    assert remove_phones(f"להתקשר {phone} בערב") == "להתקשר [הוסר] בערב"


def test_numbers_that_are_not_phones_stay():
    text = "150,000 ק״מ, מחיר 45,900, קוד פניה: TRL76765902"

    assert remove_phones(text) == text


def test_phone_in_seller_text_is_removed_when_the_data_is_loaded(tmp_path):
    listings = json.loads((SAMPLE_DATA_DIR / "listings.json").read_text(encoding="utf-8"))
    listings[0]["text"] = "מחיר סופי 050-1234567"
    (tmp_path / "listings.json").write_text(json.dumps(listings), encoding="utf-8")
    models = (SAMPLE_DATA_DIR / "models.json").read_text(encoding="utf-8")
    (tmp_path / "models.json").write_text(models, encoding="utf-8")

    data = load_data(tmp_path)

    assert data.listings[0].text == "מחיר סופי [הוסר]"
