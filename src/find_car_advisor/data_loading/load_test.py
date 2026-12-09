from find_car_advisor.data_loading.load import load_records


def test_loads_all_sample_records():
    models, listings = load_records()
    assert len(models) == 5
    assert len(listings) == 10


def test_every_listing_has_an_existing_model():
    models, listings = load_records()
    model_ids = {model.id for model in models}
    assert all(listing.model_id in model_ids for listing in listings)


def test_no_seller_personal_details():
    _, listings = load_records()
    for listing in listings:
        fields = listing.model_dump().keys()
        assert "seller_name" not in fields
        assert "phone" not in fields
