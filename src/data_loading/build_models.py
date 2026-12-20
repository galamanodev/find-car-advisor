"""בונה את מאגר הדגמים מ-data.gov.il. רץ פעם אחת, במחשב של מפתח:

    python -m src.data_loading.build_models

התוצאה נשמרת ב-data/real/models.json. ההסבר על שלושת המאגרים ואיך הם מתחברים: README.md.
"""

import json
import urllib.parse
import urllib.request
from collections import defaultdict

from src.data_loading.loader import REAL_DATA_DIR
from src.entities import CarModel

# שלושת המאגרים. בכולם כל שורה היא גרסה אחת בשנה אחת, והיא מזוהה בקוד יצרן, קוד דגם ושנה.
COUNTS_RESOURCE = "5e87a7a1-2f6f-41c1-8aec-7216d52a6cf6"  # כמה רכבים מכל גרסה על הכביש
CATALOG_RESOURCE = "142afde2-6228-49f9-8a29-9b6c3a0cbe40"  # הנתונים הטכניים של כל גרסה
PRICES_RESOURCE = "39f455bf-6db0-4926-859d-017f34eacbcb"  # המחיר של כל גרסה כשהייתה חדשה
API_URL = "https://data.gov.il/api/3/action/datastore_search"
KEY_FIELDS = ["tozeret_cd", "degem_cd", "shnat_yitzur"]

YEARS = range(2012, 2023)
TOP_MODELS = 30

# אחוז ירידת הערך: רכב מאבד 12% מהערך שלו בכל שנה, מצטבר. בלי אינפלציה.
# זו הערכה גסה, שמספיקה כדי להתאים דגם לתקציב. כיול לפי מחירי מודעות: BACKLOG.md.
VALUE_KEPT_PER_YEAR = 0.88
# השנה שממנה מחשבים את הגיל של רכב. כמו reference_year ב-experiments/midterm-llm/data/schema.json.
REFERENCE_YEAR = 2026

# במאגר הממשלתי לאותו דגם יש כמה שמות מסחריים: לפי סוג המנוע, המרכב, ולפעמים עם שגיאת הקלדה.
# הטבלה מאחדת אותם, כי קונה חושב על "קורולה 2019", ולא על הגרסה. לכל יצרן: שם מסחרי ← השם המאוחד.
MODEL_NAME_MERGES = {
    "טויוטה": {
        "COROLLA HSD SDN": "COROLLA",
        "COROLLA TS HSD": "COROLLA",
        "COROLLA SDN HSD": "COROLLA",
        "COROLLA SDN": "COROLLA",
        "COROLLA HSD HB": "COROLLA",
        "COROLLA SEDAN": "COROLLA",
        "COROLLA HB HSD": "COROLLA",
        "COROLLA SDN HV": "COROLLA",
        "COROLLA HYBRID": "COROLLA",
        "COROLLA TS HV": "COROLLA",
        "COROLLA HB HV": "COROLLA",
        "COROLLA HYBRYD": "COROLLA",
        "COROLLA SEDAN H": "COROLLA",
        "COROLLA HB": "COROLLA",
        "YARIS HYBRID": "YARIS",
        "YARIS CROSS HSD": "YARIS CROSS",
        "YARIS CROSS HYB": "YARIS CROSS",
        "C-HR HYBRID": "C-HR",
        "C-HR HYBRIB": "C-HR",
        "C HR": "C-HR",
        "C-HR HV": "C-HR",
        "CHR": "C-HR",
        "RAV 4 HYBRID": "RAV 4",
        "RAV 4 PLUG IN": "RAV 4",
        "RAV-4": "RAV 4",
        "RAV4 HYBRID": "RAV 4",
        "RAV4": "RAV 4",
        "RAV4 HYBRID AWD": "RAV 4",
        "RAV4 HIBRID": "RAV 4",
        "RAV4 HYBRIS": "RAV 4",
        "RAV 4 PRIME": "RAV 4",
        "RAV4 PRIM": "RAV 4",
        "AURIS HYBRID": "AURIS",
        "AURIS HYBRIS": "AURIS",
        "AURIS WAGON": "AURIS",
    },
    "סקודה": {
        "OCTAVIA SPACE": "OCTAVIA",
        "OCTAVIA S": "OCTAVIA",
        "OCTAVIA RS": "OCTAVIA",
        "OCTAVIA IV": "OCTAVIA",
        "OCTAVIA  S": "OCTAVIA",
        "OCTAVIA  SPACE": "OCTAVIA",
        "KODIAQ FL": "KODIAQ",
        "FABIA HATCH": "FABIA",
        "FABIA SPACE": "FABIA",
        "FABIA FL": "FABIA",
    },
    "מיצובישי": {
        "OUTLANDER PHEV": "OUTLANDER",
    },
    "מזדה": {
        "MAZDA3": "MAZDA 3",
        "MAZDA  3": "MAZDA 3",
        "MAZDA 6 WAGON": "MAZDA 6",
        "MAZDA 6 SW": "MAZDA 6",
        "MAZDA6": "MAZDA 6",
        "MAZDA 2 HYBRID": "MAZDA 2",
        "CX5": "CX-5",
        "MAZDA CX-5": "CX-5",
        "MAZDA CX-30": "CX-30",
        "MAZDA CX-3": "CX-3",
    },
    "סיאט": {
        "IBIZA FLOW": "IBIZA",
        "IBIZA ST": "IBIZA",
        "IBIZAA": "IBIZA",
    },
    "סוזוקי": {
        "SX4 CROSSOVER": "SX4",
        "SX4CROSSOVER": "SX4",
    },
    "ניסאן": {
        "QASHQAI 2": "QASHQAI",
        "QASHQAI PLUS 2": "QASHQAI",
        "MICRA II": "MICRA",
    },
    "שברולט": {
        "SPARK LS": "SPARK",
    },
    "קיה": {
        "NIRO PHEV": "NIRO",
        "NIRO PLUS PHEV": "NIRO",
        "NIRO EV": "NIRO",
        "NIRO PLUS": "NIRO",
        "NIRO PLUS EV": "NIRO",
        "NIRO HYBRID": "NIRO",
        "NIRO ELECTRIC": "NIRO",
        "SPORTAGE PHEV": "SPORTAGE",
        "SPORTAGE HEV": "SPORTAGE",
    },
    "הונדה": {
        "CIVIC TOURER": "CIVIC",
        "CIVIC 5D": "CIVIC",
        "CIVIC 4D": "CIVIC",
        "CIVIC 5D 1.5": "CIVIC",
        "CIVIC 5D 1.0": "CIVIC",
        "CIVIC  5D": "CIVIC",
        "CIVIC 1.5": "CIVIC",
        "CIVIC COUPE": "CIVIC",
        "CIVIC 5D 2.0": "CIVIC",
        "CIVIC SI": "CIVIC",
        "CIVIC 4D 1.6": "CIVIC",
        "CIVIC HYBRID": "CIVIC",
        "JAZZ HYBRID": "JAZZ",
        "JAZZ 1.5": "JAZZ",
    },
    "יונדאי": {
        "IONIQ HYBRID": "IONIQ",
        "IONIQ EV": "IONIQ",
        "I30 N": "I30",
        "TUCSON PHEV": "TUCSON",
        "TUCSON HYBRID": "TUCSON",
        "TUCSON IX35": "TUCSON",
        "ELANTRA HEV": "ELANTRA",
        "ELANTRA HYBRID": "ELANTRA",
        "KONA HYBRID": "KONA",
        "KONA EV": "KONA",
        "KONA EV64": "KONA",
    },
    "פורד": {
        "FOCUS ST": "FOCUS",
    },
    "רנו": {
        "CLIO III": "CLIO",
        "CLIO 5": "CLIO",
    },
}

# השם שהקונה רואה, לכל אחד מ-30 הדגמים.
# שם שבישראל כותבים באנגלית, כמו i10, נשאר באנגלית. ב"מזדה 3" השם הוא רק "3", כי היצרן מוצג לפניו.
DISPLAY_NAMES = {
    ("טויוטה", "COROLLA"): "קורולה",
    ("טויוטה", "YARIS"): "יאריס",
    ("טויוטה", "RAV 4"): "RAV4",
    ("טויוטה", "C-HR"): "C-HR",
    ("טויוטה", "AURIS"): "אוריס",
    ("קיה", "PICANTO"): "פיקנטו",
    ("קיה", "SPORTAGE"): "ספורטז'",
    ("קיה", "NIRO"): "נירו",
    ("סקודה", "OCTAVIA"): "אוקטביה",
    ("סקודה", "KODIAQ"): "קודיאק",
    ("יונדאי", "I10"): "i10",
    ("יונדאי", "I20"): "i20",
    ("יונדאי", "I25"): "i25",
    ("יונדאי", "I30"): "i30",
    ("יונדאי", "I35"): "i35",
    ("יונדאי", "TUCSON"): "טוסון",
    ("יונדאי", "IONIQ"): "איוניק",
    ("מיצובישי", "OUTLANDER"): "אאוטלנדר",
    ("מיצובישי", "SPACE STAR"): "ספייס סטאר",
    ("מזדה", "MAZDA 2"): "2",
    ("מזדה", "MAZDA 3"): "3",
    ("מזדה", "CX-5"): "CX-5",
    ("סיאט", "IBIZA"): "איביזה",
    ("סוזוקי", "SX4"): "SX4",
    ("ניסאן", "QASHQAI"): "קשקאי",
    ("ניסאן", "MICRA"): "מיקרה",
    ("שברולט", "SPARK"): "ספארק",
    ("סובארו", "XV"): "XV",
    ("הונדה", "CIVIC"): "סיוויק",
    ("פורד", "FOCUS"): "פוקוס",
}

# התרגום מהערכים של data.gov.il לערכים של הפרופיל: data_gov_il_mapping ב-schema.json.
DRIVE_TECHNOLOGY_TO_FUEL = {
    "היברידי רגיל": "hybrid",
    "PLUG IN": "plugin_hybrid",
    "רכב חשמלי": "electric",
}
REGULAR_DRIVE = "הנעה רגילה"
FUEL_NAME_TO_FUEL = {"בנזין": "petrol", "דיזל": "diesel"}
BODY_TO_BODY_TYPE = {
    "פנאי-שטח": "suv",
    "סדאן": "sedan",
    "הצ'בק": "hatchback",
    "סטיישן": "station",
    "MPV": "mpv",
    "קומבי": "kombi",
    "קופה": "coupe",
    "קבריולט": "convertible",
}
DRIVE_TO_4X4 = {"4X4": True, "4X2": False}
AUTOMATIC_TO_GEARBOX = {1: "automatic", 0: "manual"}


def model_name(manufacturer: str, commercial_name: str) -> str:
    """השם המאוחד של הדגם, לפי MODEL_NAME_MERGES. שם שלא בטבלה נשאר כמו שהוא."""
    return MODEL_NAME_MERGES.get(manufacturer, {}).get(commercial_name, commercial_name)


def estimated_price(prices: list[int | None], year: int) -> int | None:
    """הממוצע של מחירי הגרסאות כשהיו חדשות, פחות ירידת ערך לכל שנה. מעוגל ל-100 ₪.

    גרסה בלי מחיר, או עם מחיר 0, לא נכנסת לממוצע. אם אין אף מחיר, מחזיר None.
    """
    real_prices = [price for price in prices if price]
    if not real_prices:
        return None
    average = sum(real_prices) / len(real_prices)
    return int(round(average * VALUE_KEPT_PER_YEAR ** (REFERENCE_YEAR - year), -2))


def technical_data(catalog_row: dict) -> dict:
    """מתרגם את הנתונים הטכניים של גרסה לערכים של הפרופיל. ערך בלי תרגום עוצר את הבנייה."""
    drive_technology = catalog_row["technologiat_hanaa_nm"]
    if drive_technology == REGULAR_DRIVE:
        fuel = _translate(FUEL_NAME_TO_FUEL, catalog_row["delek_nm"], "delek_nm")
    else:
        fuel = _translate(DRIVE_TECHNOLOGY_TO_FUEL, drive_technology, "technologiat_hanaa_nm")
    seats = catalog_row["mispar_moshavim"]
    if not seats:
        raise ValueError(f"אין מספר מושבים לגרסה: {catalog_row}")
    return {
        "seats": seats,
        "fuel": fuel,
        "gearbox": _translate(AUTOMATIC_TO_GEARBOX, catalog_row["automatic_ind"], "automatic_ind"),
        "body_type": _translate(BODY_TO_BODY_TYPE, catalog_row["merkav"], "merkav"),
        "drive_4x4": _translate(DRIVE_TO_4X4, catalog_row["hanaa_nm"], "hanaa_nm"),
    }


def build_models(
    counts: list[dict], catalog: list[dict], prices: list[dict], top: int = TOP_MODELS
) -> list[CarModel]:
    """רשומה לכל דגם ושנה, של הדגמים עם הכי הרבה רכבים על הכביש. מהנפוץ ביותר, ובתוך דגם לפי שנה."""
    catalog_by_key = {_key(row): row for row in catalog}
    price_by_key = {_key(row): row["mehir"] for row in prices}

    # הגרסאות של כל דגם בכל שנה, וכמה רכבים יש מכל דגם בכל השנים.
    versions = defaultdict(list)
    cars_per_model = defaultdict(int)
    for row in counts:
        model = (row["tozar"], model_name(row["tozar"], row["kinuy_mishari"]))
        versions[(*model, row["shnat_yitzur"])].append(row)
        cars_per_model[model] += _cars_on_the_road(row)

    top_models = sorted(cars_per_model, key=cars_per_model.get, reverse=True)[:top]
    records = []
    for manufacturer, name in top_models:
        if (manufacturer, name) not in DISPLAY_NAMES:
            raise ValueError(f"אין שם לתצוגה לדגם {manufacturer} {name}. צריך להוסיף ל-DISPLAY_NAMES.")
        for year in YEARS:
            record = _build_record(
                manufacturer, name, year, versions[(manufacturer, name, year)], catalog_by_key, price_by_key
            )
            if record:
                records.append(record)
    return records


def _build_record(manufacturer, name, year, versions, catalog_by_key, price_by_key) -> CarModel | None:
    if not any(_cars_on_the_road(row) for row in versions):
        return None
    price = estimated_price([price_by_key.get(_key(row)) for row in versions], year)
    if price is None:
        return None
    most_common = max(versions, key=_cars_on_the_road)
    catalog_row = catalog_by_key.get(_key(most_common))
    if catalog_row is None:
        raise ValueError(f"אין נתונים טכניים לדגם {manufacturer} {name} {year}, קוד דגם {most_common['degem_cd']}.")
    return CarModel(
        id=f"{manufacturer}-{name.lower().replace(' ', '-')}-{year}",
        manufacturer=manufacturer,
        name=DISPLAY_NAMES[(manufacturer, name)],
        year=year,
        trim=catalog_row["ramat_gimur"],
        estimated_price=price,
        **technical_data(catalog_row),
    )


def _cars_on_the_road(count_row: dict) -> int:
    """כמה רכבים יש מהגרסה. שורה בלי מספר נחשבת 0."""
    return count_row["mispar_rechavim_pailim"] or 0


def _key(row: dict) -> tuple:
    return tuple(row[field] for field in KEY_FIELDS)


def _translate(table: dict, value, field: str):
    if value not in table:
        raise ValueError(f"אין תרגום לערך {value!r} בשדה {field}. צריך להוסיף אותו ל-build_models.py.")
    return table[value]


def download(resource_id: str, fields: list[str]) -> list[dict]:
    """מוריד מ-data.gov.il את השורות של רכב פרטי בשנים של המאגר, רק עם השדות שצריך."""
    filters = {"sug_degem": "P", "shnat_yitzur": list(YEARS)}
    rows = []
    page_size = 32_000
    while True:
        query = urllib.parse.urlencode(
            {
                "resource_id": resource_id,
                "filters": json.dumps(filters),
                "fields": ",".join(fields),
                "limit": page_size,
                "offset": len(rows),
            }
        )
        with urllib.request.urlopen(f"{API_URL}?{query}", timeout=300) as response:
            page = json.load(response)["result"]["records"]
        rows += page
        if len(page) < page_size:
            return rows


def main() -> None:
    counts = download(COUNTS_RESOURCE, [*KEY_FIELDS, "tozar", "kinuy_mishari", "mispar_rechavim_pailim"])
    catalog = download(
        CATALOG_RESOURCE,
        [
            *KEY_FIELDS,
            "ramat_gimur",
            "mispar_moshavim",
            "automatic_ind",
            "hanaa_nm",
            "delek_nm",
            "technologiat_hanaa_nm",
            "merkav",
        ],
    )
    prices = download(PRICES_RESOURCE, [*KEY_FIELDS, "mehir"])
    models = build_models(counts, catalog, prices)

    REAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = REAL_DATA_DIR / "models.json"
    path.write_text(
        json.dumps([model.model_dump(exclude={"image"}) for model in models], ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"נשמרו {len(models)} רשומות של {len({model.full_name for model in models})} דגמים ב-{path}")


if __name__ == "__main__":
    main()
