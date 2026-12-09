from find_car_advisor.entities import BuyerPreferences, ListingProfile, ModelProfile
from find_car_advisor.llm.profiles import (
    build_buyer_listing_profile,
    build_buyer_model_profile,
)


def test_buyer_model_profile_is_a_model_profile():
    profile = build_buyer_model_profile(BuyerPreferences(text="עד 80 אלף"))
    assert isinstance(profile, ModelProfile)


def test_buyer_listing_profile_is_a_listing_profile():
    profile = build_buyer_listing_profile(BuyerPreferences(budget=80000), ["m1"])
    assert isinstance(profile, ListingProfile)
