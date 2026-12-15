from pathlib import Path

from src.entities import BuyerToListingProfile, CarCondition, ListingProfile
from src.recommendation.recommendation import recommend

PRODUCT_FILE = Path(__file__).parents[2] / "docs/product.md"


def make_recommendation():
    return recommend(
        CarCondition(damage=0.9, damaged_images=1),
        BuyerToListingProfile(),
        ListingProfile(listing_id="corolla-1", model_id="corolla"),
    )


def test_recommendation_has_a_score_and_an_explanation():
    recommendation = make_recommendation()

    assert 1 <= recommendation.score <= 10
    assert recommendation.explanation


def test_recommendation_has_the_fixed_sentence_from_the_product_document():
    product_text = " ".join(PRODUCT_FILE.read_text(encoding="utf-8").split())

    assert f'"{make_recommendation().disclaimer}"' in product_text
