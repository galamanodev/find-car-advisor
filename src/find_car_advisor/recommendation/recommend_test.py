from find_car_advisor.entities import (
    ImageAnalysis,
    Listing,
    ListingProfile,
    VehicleCondition,
)
from find_car_advisor.llm.explanations import RECOMMENDATION_EXPLANATION
from find_car_advisor.recommendation.recommend import recommend

PRODUCT_SENTENCE = (
    "ההמלצה נוצרה על ידי מערכת בינה מלאכותית ועלולה לטעות. "
    "לפני קנייה, מומלץ לבדוק את הרכב במכון."
)


def test_recommendation_has_score_explanation_and_exact_sentence():
    listing = Listing(id="1", model_id="a", price=1, year=2019, mileage_km=0, hand=1)
    analysis = ImageAnalysis(condition=VehicleCondition(label="תקין", damaged_count=0))
    result = recommend(analysis, ListingProfile(), listing)
    assert 0 <= result.score <= 10
    assert result.explanation == RECOMMENDATION_EXPLANATION
    assert result.disclaimer == PRODUCT_SENTENCE
