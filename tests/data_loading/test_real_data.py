"""בודק את הנתונים האמיתיים שנשמרו בריפו, בתיקייה data/real. בלי אינטרנט."""

import json

from src.data_loading.build_models import REAL_DATA_DIR, YEARS
from src.entities import CarModel


def _real_models() -> list[CarModel]:
    rows = json.loads((REAL_DATA_DIR / "models.json").read_text(encoding="utf-8"))
    return [CarModel(**row) for row in rows]


def test_real_models_have_30_models():
    models = _real_models()

    assert len({(model.manufacturer, model.name) for model in models}) == 30


def test_real_models_have_one_record_for_each_model_and_year():
    models = _real_models()

    assert len({model.id for model in models}) == len(models)
    assert len({(model.manufacturer, model.name, model.year) for model in models}) == len(models)
    assert all(model.year in YEARS for model in models)
    assert all(model.estimated_price > 0 for model in models)
