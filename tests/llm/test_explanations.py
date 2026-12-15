from src.entities import (
    BuyerToListingProfile,
    BuyerToModelProfile,
    CarCondition,
    ListingProfile,
    ModelProfile,
)
from src.llm.explanations import explain_model, explain_recommendation


def test_model_explanation_names_the_model():
    model_profile = ModelProfile(model_id="corolla", model_name="טויוטה קורולה")

    explanation = explain_model(BuyerToModelProfile(), model_profile)

    assert "טויוטה קורולה" in explanation


def test_recommendation_explanation_covers_images_reasons_and_what_to_check():
    explanation = explain_recommendation(
        7,
        CarCondition(damage=0.9, damaged_images=1),
        BuyerToListingProfile(),
        ListingProfile(listing_id="corolla-1", model_id="corolla"),
    )

    assert "בתמונות" in explanation
    assert "למה לקנות" in explanation
    assert "מה לבדוק" in explanation
