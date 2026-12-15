from src.entities import BuyerToModelProfile
from src.model_search.search import search_models


def test_returns_all_models_in_the_index_order_for_any_buyer():
    index = ["model-b", "model-a", "model-c"]

    family_buyer = search_models(BuyerToModelProfile(tags=["family"]), "רכב משפחתי", index)
    cheap_buyer = search_models(BuyerToModelProfile(budget_max=20000), "", index)

    assert family_buyer == cheap_buyer == index
