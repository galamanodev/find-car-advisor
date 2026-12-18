import json
from collections import Counter

import pytest

from src.data_loading.loader import SAMPLE_DATA_DIR, load_data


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
