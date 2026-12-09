from find_car_advisor.entities import Listing
from find_car_advisor.image_analysis.analyze import analyze_listing


def test_condition_is_fine_with_no_damaged_images():
    listing = Listing(
        id="1", model_id="a", price=1, year=2019, mileage_km=0, hand=1, images=["a.jpg", "b.jpg"]
    )
    analysis = analyze_listing(listing)
    assert analysis.condition.label == "תקין"
    assert analysis.condition.damaged_count == 0
    assert len(analysis.results) == 2
