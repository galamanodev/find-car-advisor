from find_car_advisor.entities import Listing, ListingProfile
from find_car_advisor.listing_search.search import search_listings

LISTINGS = [
    Listing(id="1", model_id="a", price=1, year=2019, mileage_km=0, hand=1),
    Listing(id="2", model_id="b", price=1, year=2019, mileage_km=0, hand=1),
    Listing(id="3", model_id="a", price=1, year=2019, mileage_km=0, hand=1),
    Listing(id="4", model_id="c", price=1, year=2019, mileage_km=0, hand=1),
]


def test_one_model_returns_only_its_listings_in_order():
    result = search_listings(ListingProfile(), ["a"], LISTINGS)
    assert [listing.id for listing in result] == ["1", "3"]


def test_two_models_return_both_in_file_order():
    result = search_listings(ListingProfile(), ["a", "b"], LISTINGS)
    assert [listing.id for listing in result] == ["1", "2", "3"]
