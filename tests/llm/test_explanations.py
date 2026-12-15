from src.entities import BuyerToModelProfile, ModelProfile
from src.llm.explanations import explain_model


def test_model_explanation_names_the_model():
    model_profile = ModelProfile(model_id="corolla", model_name="טויוטה קורולה")

    explanation = explain_model(BuyerToModelProfile(), model_profile)

    assert "טויוטה קורולה" in explanation
