import pytest
from pydantic import ValidationError

from find_car_advisor.entities import (
    BuyerPreferences,
    CarModel,
    ImageAnalysis,
    ImageResult,
    Listing,
    ListingProfile,
    ModelProfile,
    PrebuildResult,
    Recommendation,
    VehicleCondition,
)


def test_valid_entities_are_created():
    model = CarModel(id="m1", manufacturer="טויוטה", model="קורולה", year=2019)
    listing = Listing(id="l1", model_id="m1", price=80000, year=2019, mileage_km=90000, hand=2)
    condition = VehicleCondition(label="תקין", damaged_count=0)
    analysis = ImageAnalysis(
        results=[ImageResult(image="a.jpg", relevant=True, label="תקין", probability=0.1)],
        condition=condition,
    )
    recommendation = Recommendation(score=7, explanation="הסבר", disclaimer="משפט")
    prebuild = PrebuildResult(
        model_profiles={"m1": ModelProfile()}, listing_profiles={"l1": ListingProfile()}
    )

    assert model.display_name == "טויוטה קורולה 2019"
    assert listing.model_id == model.id
    assert analysis.condition.damaged_count == 0
    assert recommendation.score == 7
    assert BuyerPreferences().budget is None
    assert "m1" in prebuild.model_profiles


@pytest.mark.parametrize(
    "make_invalid",
    [
        lambda: Listing(id="l1", model_id="m1", price=-1, year=2019, mileage_km=0, hand=1),
        lambda: Listing(id="l1", model_id="m1", price=1, year=2019, mileage_km=0, hand=0),
        lambda: BuyerPreferences(budget=0),
        lambda: ImageResult(image="a.jpg", relevant=True, label="שבור", probability=0.5),
        lambda: ImageResult(image="a.jpg", relevant=True, label="תקין", probability=1.5),
        lambda: Recommendation(score=11, explanation="", disclaimer=""),
    ],
)
def test_invalid_values_are_rejected(make_invalid):
    with pytest.raises(ValidationError):
        make_invalid()
