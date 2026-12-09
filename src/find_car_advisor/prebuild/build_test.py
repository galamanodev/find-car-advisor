from find_car_advisor.data_loading.load import load_records
from find_car_advisor.prebuild.build import build_profiles_and_indexes


def test_profile_for_every_model_and_listing():
    models, listings = load_records()
    result = build_profiles_and_indexes(models, listings)
    assert set(result.model_profiles) == {model.id for model in models}
    assert set(result.listing_profiles) == {listing.id for listing in listings}
