import json
from pathlib import Path

import pytest

from src.data_loading.build_models import (
    BODY_TO_BODY_TYPE,
    build_models,
    estimated_price,
    model_name,
    technical_data,
)

SCHEMA_FILE = Path(__file__).parents[2] / "experiments/midterm-llm/data/schema.json"

CATALOG_ROW = {
    "ramat_gimur": "SUN",
    "mispar_moshavim": 5,
    "automatic_ind": 1,
    "hanaa_nm": "4X2",
    "delek_nm": "בנזין",
    "technologiat_hanaa_nm": "הנעה רגילה",
    "merkav": "סדאן",
}


def _version(code, year, name, cars, price, **catalog):
    """גרסה אחת בשלושת המאגרים: כמויות, דגמים ומחירון."""
    key = {"tozeret_cd": 413, "degem_cd": code, "shnat_yitzur": year}
    count = {**key, "tozar": "טויוטה", "kinuy_mishari": name, "mispar_rechavim_pailim": cars}
    return count, {**key, **CATALOG_ROW, **catalog}, {**key, "mehir": price}


def _build(versions, top=30):
    counts, catalog, prices = (list(rows) for rows in zip(*versions, strict=True))
    return build_models(counts, catalog, prices, top=top)


def test_estimated_price_loses_12_percent_a_year_from_the_average():
    assert estimated_price([100_000], 2022) == 60_000


def test_estimated_price_averages_the_versions_and_rounds_to_100():
    assert estimated_price([90_000, 110_000], 2026) == 100_000
    assert estimated_price([100_049], 2026) == 100_000
    assert estimated_price([100_060], 2026) == 100_100


def test_version_without_a_price_is_left_out_of_the_average():
    assert estimated_price([0, None, 100_000], 2026) == 100_000


def test_year_with_no_price_at_all_has_no_estimated_price():
    assert estimated_price([0, None], 2026) is None


def test_variants_of_a_name_are_merged_into_one_model():
    assert model_name("טויוטה", "COROLLA HSD SDN") == "COROLLA"
    assert model_name("טויוטה", "COROLLA") == "COROLLA"
    assert model_name("טויוטה", "COROLLA CROSS") == "COROLLA CROSS"


@pytest.mark.parametrize(
    ("catalog", "fuel"),
    [
        ({"delek_nm": "בנזין", "technologiat_hanaa_nm": "הנעה רגילה"}, "petrol"),
        ({"delek_nm": "דיזל", "technologiat_hanaa_nm": "הנעה רגילה"}, "diesel"),
        ({"delek_nm": "חשמל/בנזין", "technologiat_hanaa_nm": "היברידי רגיל"}, "hybrid"),
        ({"delek_nm": "חשמל/בנזין", "technologiat_hanaa_nm": "PLUG IN"}, "plugin_hybrid"),
        ({"delek_nm": "חשמל", "technologiat_hanaa_nm": "רכב חשמלי"}, "electric"),
    ],
)
def test_fuel_is_translated_to_the_schema_values(catalog, fuel):
    assert technical_data({**CATALOG_ROW, **catalog})["fuel"] == fuel


def test_technical_data_is_translated_to_the_schema_values():
    row = {**CATALOG_ROW, "automatic_ind": 0, "hanaa_nm": "4X4", "merkav": "פנאי-שטח"}

    assert technical_data(row) == {
        "seats": 5,
        "fuel": "petrol",
        "gearbox": "manual",
        "body_type": "suv",
        "drive_4x4": True,
    }


def test_body_types_are_translated_like_in_the_experiment_schema():
    # בסכמה התרגום כתוב כטקסט: "merkav: פנאי-שטח = suv, סדאן = sedan, ...".
    mapping = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))["data_gov_il_mapping"]["body_type"]
    pairs = mapping.removeprefix("merkav: ").split(", ")

    assert dict(pair.split(" = ") for pair in pairs) == BODY_TO_BODY_TYPE


def test_value_without_a_translation_stops_with_the_value_in_the_message():
    with pytest.raises(ValueError, match='גפמ"'):
        technical_data({**CATALOG_ROW, "delek_nm": 'גפמ"'})


@pytest.mark.parametrize("seats", [None, 0])
def test_version_without_seats_stops_with_a_clear_message(seats):
    with pytest.raises(ValueError, match="אין מספר מושבים"):
        technical_data({**CATALOG_ROW, "mispar_moshavim": seats})


def test_one_record_for_each_model_and_year_with_the_versions_merged():
    models = _build(
        [
            _version(1, 2019, "COROLLA", 100, 100_000),
            _version(2, 2019, "COROLLA HSD SDN", 300, 120_000),
        ]
    )

    assert len(models) == 1
    assert models[0].manufacturer == "טויוטה"
    assert models[0].name == "קורולה"
    assert models[0].year == 2019
    assert models[0].estimated_price == estimated_price([100_000, 120_000], 2019)


def test_technical_data_comes_from_the_version_with_the_most_cars():
    models = _build(
        [
            _version(1, 2019, "COROLLA", 100, 100_000, ramat_gimur="GLI"),
            _version(2, 2019, "COROLLA HSD SDN", 300, 120_000, technologiat_hanaa_nm="היברידי רגיל"),
        ]
    )

    assert models[0].fuel == "hybrid"
    assert models[0].trim == "SUN"


def test_version_missing_from_the_catalog_stops_with_a_clear_message():
    count, _, price = _version(77, 2019, "COROLLA", 100, 100_000)

    with pytest.raises(ValueError, match="COROLLA 2019.*77"):
        build_models([count], [], [price])


def test_year_without_cars_on_the_road_has_no_record():
    models = _build([_version(1, 2019, "COROLLA", 100, 100_000), _version(2, 2020, "COROLLA", 0, 100_000)])

    assert [model.year for model in models] == [2019]


def test_year_without_a_price_has_no_record():
    models = _build([_version(1, 2019, "COROLLA", 100, 100_000), _version(2, 2020, "COROLLA", 100, 0)])

    assert [model.year for model in models] == [2019]


def test_only_the_models_with_the_most_cars_are_kept_most_common_first():
    models = _build(
        [
            _version(1, 2019, "YARIS", 50, 80_000),
            _version(2, 2019, "COROLLA", 100, 100_000),
            _version(3, 2018, "COROLLA", 100, 100_000),
            _version(4, 2019, "AURIS", 10, 90_000),
        ],
        top=2,
    )

    assert [(model.name, model.year) for model in models] == [
        ("קורולה", 2018),
        ("קורולה", 2019),
        ("יאריס", 2019),
    ]


def test_model_id_is_made_of_the_manufacturer_the_name_and_the_year():
    models = _build([_version(1, 2019, "RAV 4 HYBRID", 100, 150_000)])

    assert models[0].id == "טויוטה-rav-4-2019"


def test_model_without_a_display_name_stops_with_the_name_in_the_message():
    with pytest.raises(ValueError, match="HILUX"):
        _build([_version(1, 2019, "HILUX", 100, 150_000)])
