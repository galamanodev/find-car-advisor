import pytest

from src.data_loading.loader import remove_phones
from src.data_loading.prepare_listings import missing, prepare, read_collected


def _listing(code, model="קורולה", year=2019, **fields):
    """מודעה כמו שהיא בקובץ שגל ועומר אספו."""
    return {
        "url": f"https://www.yad2.co.il/vehicles/item/{code}?opened-from=feed",
        "manufacturer": "טויוטה",
        "model": f"{model} שנת שניה 95,000 ק״מ",
        "year": year,
        "price": 80_000,
        "mileage_km": 95_000,
        "hand": 2,
        "area": "חיפה",
        "text": "שמורה",
        "image_urls": ["https://img.yad2.co.il/1.jpg", "https://img.yad2.co.il/2.jpg"],
        "shows_damage": False,
        "damage_note": "",
        **fields,
    }


@pytest.mark.parametrize(
    "phone",
    ["050-1234567", "0501234567", "052 123 4567", "+972-52-1234567", "03-1234567", "054-123-4567"],
)
def test_phone_in_seller_text_is_removed(phone):
    assert remove_phones(f"להתקשר {phone} בערב") == "להתקשר [הוסר] בערב"


def test_numbers_that_are_not_phones_stay():
    text = "150,000 ק״מ, מחיר 45,900, קוד פניה: TRL76765902"

    assert remove_phones(text) == text


def test_collected_file_with_a_trailing_comma_can_be_read(tmp_path):
    path = tmp_path / "listings.json"
    path.write_text('[{"images": ["a", "b",], "year": 2019,},]', encoding="utf-8")

    assert read_collected(path) == [{"images": ["a", "b"], "year": 2019}]


def test_listing_gets_an_id_from_its_link_and_a_clean_model_name():
    [listing] = prepare([_listing("z7x0ykkz")])

    assert listing["id"] == "yad2-z7x0ykkz"
    assert listing["url"] == "https://www.yad2.co.il/vehicles/item/z7x0ykkz"
    assert listing["model"] == "קורולה"
    assert listing["model_name"] == "COROLLA"


def test_same_listing_twice_is_kept_once():
    assert len(prepare([_listing("a1"), _listing("a1")])) == 1


def test_area_of_the_whole_country_is_left_empty():
    [listing] = prepare([_listing("a1", area="כל הארץ")])

    assert listing["area"] == ""


def test_phone_is_removed_before_the_listing_is_saved():
    [listing] = prepare([_listing("a1", text="מחיר סופי 050-1234567")])

    assert listing["text"] == "מחיר סופי [הוסר]"


def test_listing_of_a_model_that_is_not_collected_is_dropped():
    assert prepare([_listing("a1", model="היילקס")]) == []


def test_every_listing_is_kept_even_more_than_five_for_a_model():
    listings = [_listing(f"a{number}", year=2019) for number in range(7)]

    assert len(prepare(listings)) == 7


def test_listing_with_a_monthly_payment_instead_of_a_price_is_dropped():
    assert prepare([_listing("a1", price=960)]) == []


def test_missing_lists_what_the_spec_still_needs():
    listings = prepare([_listing("a1", year=2019), _listing("a2", year=2019, text=" ")])

    report = missing(listings)

    assert "COROLLA: חסרות 3 מודעות; חסרות 2 שנים שונות" in report
    assert "YARIS: חסרות 5 מודעות; חסרות 3 שנים שונות" in report
    assert "מודעות עם נזק: חסרות 5" in report
    assert "yad2-a2: אין טקסט" in report


def test_missing_lists_listings_with_less_than_two_images():
    listings = prepare([_listing("a1", image_urls=["https://img.yad2.co.il/1.jpg"])])

    assert "yad2-a1: פחות מ-2 תמונות" in missing(listings)
