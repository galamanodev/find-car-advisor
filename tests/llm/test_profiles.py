from src.data_loading.loader import SAMPLE_DATA_DIR, load_data
from src.entities import BuyerRequest
from src.llm.profiles import (
    build_buyer_to_listing_profile,
    build_buyer_to_model_profile,
    build_listing_profile,
    build_model_profile,
)


def test_model_profile_keeps_the_model_name_so_search_can_find_it():
    model = load_data(SAMPLE_DATA_DIR).models[0]

    profile = build_model_profile(model)

    assert profile.model_id == model.id
    assert profile.model_name == f"{model.manufacturer} {model.name}"


def test_listing_profile_keeps_the_parameters_of_the_listing():
    listing = load_data(SAMPLE_DATA_DIR).listings[0]

    profile = build_listing_profile(listing)

    assert (profile.listing_id, profile.model_id) == (listing.id, listing.model_id)
    assert profile.price == listing.price
    assert profile.year == listing.year
    assert profile.mileage_km == listing.mileage_km
    assert profile.hand == listing.hand
    assert profile.area == listing.area


def test_buyer_to_model_profile_is_the_same_for_every_request():
    family = build_buyer_to_model_profile(BuyerRequest(text="רכב משפחתי", tags=["family"]))
    cheap = build_buyer_to_model_profile(BuyerRequest(budget_max=20000))

    assert family == cheap


def test_buyer_to_listing_profile_is_the_same_for_every_request():
    family = build_buyer_to_listing_profile(BuyerRequest(text="יד ראשונה", tags=["family"]))
    cheap = build_buyer_to_listing_profile(BuyerRequest(budget_max=20000))

    assert family == cheap
