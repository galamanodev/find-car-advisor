import json
from pathlib import Path

from src.entities import TAGS, BuyerRequest, BuyerToModelProfile

SCHEMA_FILE = Path(__file__).parents[1] / "experiments/midterm-llm/data/schema.json"


def test_buyer_to_model_profile_matches_the_experiment_schema():
    schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))

    assert list(BuyerToModelProfile.model_fields) == [*schema["params_order"], "tags"]
    assert list(TAGS) == schema["tags"]


def test_request_with_only_text_is_valid():
    assert BuyerRequest(text="רכב משפחתי").find_problem() is None


def test_request_with_only_one_side_of_the_budget_is_valid():
    assert BuyerRequest(budget_max=80000).find_problem() is None
    assert BuyerRequest(budget_min=80000).find_problem() is None


def test_request_with_only_a_tag_is_valid():
    assert BuyerRequest(tags=["family"]).find_problem() is None


def test_empty_request_asks_to_fill_at_least_one_thing():
    assert "לפחות דבר אחד" in BuyerRequest().find_problem()


def test_text_of_spaces_counts_as_empty():
    assert "לפחות דבר אחד" in BuyerRequest(text="  \n ").find_problem()


def test_minimum_budget_above_the_maximum_asks_to_fix_it():
    problem = BuyerRequest(budget_min=90000, budget_max=80000).find_problem()

    assert "התקציב המינימלי גדול מהמקסימלי" in problem


def test_equal_budget_sides_are_valid():
    assert BuyerRequest(budget_min=80000, budget_max=80000).find_problem() is None
