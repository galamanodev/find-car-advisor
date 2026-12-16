from src.data_loading.loader import SAMPLE_DATA_DIR, load_data
from src.prebuild.builder import load_build, save_build


def test_saved_build_has_a_profile_for_every_model_and_listing(tmp_path):
    data = load_data(SAMPLE_DATA_DIR)

    save_build(data, tmp_path / "build")
    build = load_build(tmp_path / "build")

    assert [p.model_id for p in build.model_profiles] == [m.id for m in data.models]
    assert [p.listing_id for p in build.listing_profiles] == [item.id for item in data.listings]


def test_saved_build_has_an_index_of_models_and_an_index_of_listings(tmp_path):
    data = load_data(SAMPLE_DATA_DIR)

    save_build(data, tmp_path / "build")
    build = load_build(tmp_path / "build")

    assert build.model_index == [model.id for model in data.models]
    assert build.listing_index == {
        model.id: [item.id for item in data.listings if item.model_id == model.id]
        for model in data.models
    }


def test_building_again_replaces_the_previous_build(tmp_path):
    data = load_data(SAMPLE_DATA_DIR)
    save_build(data, tmp_path)

    data.listings.pop()
    save_build(data, tmp_path)

    assert len(load_build(tmp_path).listing_profiles) == 5
