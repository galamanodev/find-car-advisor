from src.entities import BuyerToListingProfile
from src.listing_search.search import search_listings

INDEX = {"model-a": ["a1", "a2"], "model-b": ["b1", "b2"], "model-c": ["c1"]}


def test_returns_all_listings_of_the_chosen_models_and_only_them():
    assert search_listings(BuyerToListingProfile(), ["model-a", "model-c"], INDEX) == [
        "a1",
        "a2",
        "c1",
    ]


def test_order_does_not_depend_on_the_buyer():
    cheap = search_listings(BuyerToListingProfile(price=20000), ["model-b"], INDEX)
    near = search_listings(BuyerToListingProfile(area="צפון"), ["model-b"], INDEX)

    assert cheap == near == ["b1", "b2"]
