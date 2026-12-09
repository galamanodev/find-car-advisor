from find_car_advisor.entities import (
    CarModel,
    ImageAnalysis,
    Listing,
    ListingProfile,
    ModelProfile,
    VehicleCondition,
)
from find_car_advisor.llm.explanations import explain_model, explain_recommendation


def test_explain_model_returns_text():
    model = CarModel(id="m1", manufacturer="טויוטה", model="קורולה", year=2019)
    assert explain_model(ModelProfile(), model)


def test_explain_recommendation_returns_text():
    listing = Listing(id="l1", model_id="m1", price=1, year=2019, mileage_km=0, hand=1)
    analysis = ImageAnalysis(condition=VehicleCondition(label="תקין", damaged_count=0))
    assert explain_recommendation(analysis, ListingProfile(), listing)
