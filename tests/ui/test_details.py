"""השורות שמתארות דגם ומודעה, גם כשחסר פרט."""

from src.data_loading.loader import SAMPLE_DATA_DIR, load_data
from src.ui.listing_details import listing_caption
from src.ui.models import model_caption


def test_listing_without_an_area_has_no_empty_place_in_its_line():
    listing = load_data(SAMPLE_DATA_DIR).listings[0]

    assert listing_caption(listing) == "שנת 2019, 78,000 ק״מ, יד 1, מרכז"
    assert listing_caption(listing.model_copy(update={"area": ""})) == "שנת 2019, 78,000 ק״מ, יד 1"


def test_model_without_a_trim_has_no_empty_place_in_its_line():
    model = load_data(SAMPLE_DATA_DIR).models[0]

    assert model_caption(model) == "שנת 2019, היברידית. מחיר משוער: 85,000 ₪"
    assert model_caption(model.model_copy(update={"trim": ""})) == "שנת 2019. מחיר משוער: 85,000 ₪"
