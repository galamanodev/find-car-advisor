from find_car_advisor.entities import CarModel, ModelProfile
from find_car_advisor.model_search.search import search_models


def test_returns_all_models_in_file_order():
    models = [
        CarModel(id="a", manufacturer="x", model="a", year=2019),
        CarModel(id="b", manufacturer="x", model="b", year=2019),
    ]
    assert [m.id for m in search_models(ModelProfile(), models)] == ["a", "b"]
