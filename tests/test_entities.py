import json
from pathlib import Path

from src.entities import TAGS, BuyerToModelProfile

SCHEMA_FILE = Path(__file__).parents[1] / "experiments/midterm-llm/data/schema.json"


def test_buyer_to_model_profile_matches_the_experiment_schema():
    schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))

    assert list(BuyerToModelProfile.model_fields) == [*schema["params_order"], "tags"]
    assert list(TAGS) == schema["tags"]
