"""Approach 1: hand-written rules (regex), no language model.

Written and tuned on train and val only. It is a real baseline, not a strawman:
it reads numbers in Hebrew words, ranges, ages, negation, and brand names in both languages.
"""
import re

from midterm_lib import KEYS

REF_YEAR = 2026

# ---------------------------------------------------------------- Hebrew number words -> digits

UNITS = {"אחת": 1, "אחד": 1, "שתיים": 2, "שניים": 2, "שני": 2, "שתי": 2, "שלוש": 3, "שלושה": 3, "ארבע": 4, "ארבעה": 4,
         "חמש": 5, "חמישה": 5, "שש": 6, "שישה": 6, "שבע": 7, "שבעה": 7, "שמונה": 8, "תשע": 9, "תשעה": 9,
         "עשר": 10, "עשרה": 10}
TENS = {"עשרים": 20, "שלושים": 30, "ארבעים": 40, "חמישים": 50, "שישים": 60, "שבעים": 70, "שמונים": 80, "תשעים": 90}
HUNDREDS = {"מאה": 100, "מאתיים": 200, "שלוש מאות": 300, "ארבע מאות": 400}
NUMWORD = {**UNITS, **TENS, **HUNDREDS, "אלף": 1000, "אלפיים": 2000}
NUMWORD.update({"שלושמאות": 300, "ארבעמאות": 400})
_word_alt = "|".join(sorted(map(re.escape, NUMWORD), key=len, reverse=True))
_first_alt = "|".join(sorted(map(re.escape, [w for w in NUMWORD if w != "אלף"]), key=len, reverse=True))
# a run of number words: the first may carry a prefix letter (ל, מ, ב, ה, ו); later words only "ו" (and).
# so "שישים לשמונים" is two numbers, "מאה ועשרים אלף" is one. A lone "אלף" after digits stays a word.
NUM_RUN = re.compile(rf"(?<![\w])([ולמבה]?(?:{_first_alt}))((?:\s+ו?(?:{_word_alt}))*)(?![\w])")


def _words_value(words):
    words = [w[1:] if w not in NUMWORD and w[1:] in NUMWORD else w for w in words]
    if words and words[0] == "אלפיים":  # a year: אלפיים ועשרים ואחת
        return 2000 + sum(NUMWORD[w] for w in words[1:])
    if "אלף" in words:  # מאה ועשרים אלף
        i = words.index("אלף")
        head = sum(NUMWORD[w] for w in words[:i]) or 1
        return head * 1000 + sum(NUMWORD[w] for w in words[i + 1:])
    return sum(NUMWORD[w] for w in words)


def words_to_digits(text):
    text = text.replace("שלוש מאות", "שלושמאות").replace("ארבע מאות", "ארבעמאות")

    def repl(m):
        words = (m.group(1) + m.group(2)).split()
        prefix = m.group(1)[0] if m.group(1) not in NUMWORD and m.group(1)[1:] in NUMWORD else ""
        # a lone unit word ("שבעה") is kept as a word unless followed by a seats word; handled in seats
        return f"{prefix}{_words_value(words)}"
    text = re.sub(r"חצי מיליון", "500000", text)
    return NUM_RUN.sub(repl, text)


# ---------------------------------------------------------------- helpers

NEG = re.compile(r"(?:^|\s)(?:ו?לא|בלי|ללא|אין|not|no|without)\s+(?:\S+\s+){0,2}$", re.IGNORECASE)


def negated(text, start):
    """True when one of the 3 words before position `start` is a negation."""
    return bool(NEG.search(text[:start]))


def find(pattern, text):
    """First match of `pattern` that is not negated, else None."""
    for m in re.finditer(pattern, text, flags=re.IGNORECASE):
        if not negated(text, m.start()):
            return m
    return None


KM = r"\s*(?:ק[\"״']?מ|קמ|קילומטר|km)"
PRICE_UNIT = r"\s*(?:אלף|א['׳]|k|K|ש[\"״]ח|שקל|₪)"


def _money(v):
    v = int(v)
    return v * 1000 if v < 1000 else v


KM_BEFORE = re.compile(r"(?:ק[\"״']?מ|קמ|קילומט\S*|km|mileage)\s+(?:\S+\s+){0,2}$", re.IGNORECASE)


def extract_budget(t):
    bmin = bmax = None
    num = r"(\d[\d,\.]*)"
    # ranges: בין X ל-Y (with or without a unit at the end)
    m = re.search(rf"בין\s*{num}(?:{PRICE_UNIT})?\s*(?:ל-?|לבין\s*|עד\s*)\s*-?{num}(?!{KM})", t)
    if m:
        a, b = (int(x.replace(",", "").split(".")[0]) for x in m.groups())
        if not (2000 <= a <= 2026 and 2000 <= b <= 2026):
            return _money(a), _money(b)
    m = re.search(rf"between\s*{num}\s*k?\s*(?:and|-|to)\s*{num}\s*k", t, flags=re.IGNORECASE)
    if m:
        return tuple(_money(int(x.replace(",", "").split(".")[0])) for x in m.groups())
    for m in re.finditer(rf"(עד|מקסימום|בסביבות|סביב|באזור|תקציב(?:\s+של)?(?:\s+עד)?|לפחות|מעל|מינימום|up to|under|max|budget(?: max)?|around)?\s*{num}(?!\d)(?!(?:{PRICE_UNIT})?{KM})({PRICE_UNIT})?(?!\d)", t, flags=re.IGNORECASE):
        cue, val, unit = m.group(1), m.group(2), m.group(3)
        if KM_BEFORE.search(t[max(0, m.start() - 25):m.start()]):
            continue  # "קמ נמוך עד 30 אלף": mileage, not money
        v = int(val.replace(",", "").split(".")[0])
        if 1990 <= v <= 2030 and not unit:
            continue  # a year
        is_price = bool(unit) or v >= 10000 or (bool(cue) and (10 <= v <= 500 or 1000 <= v < 10000))
        if not is_price:
            continue
        v = _money(v)
        if not 1000 <= v <= 500000:
            continue
        if cue and cue.lower() in ("לפחות", "מעל", "מינימום"):
            bmin = bmin or v
        else:
            bmax = bmax or v
    return bmin, bmax


def extract_years(t):
    ymin = ymax = None
    yr = r"(20[0-2]\d)"
    m = re.search(rf"(?:בין\s*)?{yr}\s*(?:עד|-|–|ל-?|לבין|/|\.\.|to|and|\s)\s*{yr}", t)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.search(rf"לא\s+(?:יותר\s+)?חדש(?:ה)?\s+מ-?\s*{yr}", t)
    if m:
        ymax = int(m.group(1))
    m = re.search(rf"(?<!חדש )(?<!חדשה )(?:משנת|משנתון|מ-|מ|מינימום שנתון|מעל שנת|משנה)\s*{yr}|{yr}\s*(?:ומעלה|והלאה|\+|and up|or newer)", t)
    if m:
        ymin = int(m.group(1) or m.group(2))
    elif ymax is None:
        years = re.findall(rf"(?<!\d){yr}(?!\d)", t)
        if len(years) == 1:  # a single year alone ("ג'וק 2020"): both ends
            return int(years[0]), int(years[0])
    m = re.search(r"(?:לא\s+)?(?:יותר\s+)?(?:מ)?(?:בן|בת|גיל)\s*(\d{1,2})(?:\s*שנים)?", t)
    if m and ymin is None and re.search(r"(לא יותר מ|עד גיל|מקסימום|עד)\s*(?:בן|בת|גיל)", t):
        ymin = REF_YEAR - int(m.group(1))
    return ymin, ymax


def extract_seats(t):
    m = re.search(r"(\d)\s*(?:מקומות|מושבים)", t)
    if m:
        return int(m.group(1))
    m = re.search(r"(" + "|".join(UNITS) + r")\s*(?:מקומות|מושבים)", t)
    return UNITS[m.group(1)] if m else None


FUEL = {"plugin_hybrid": r"פלאג|plug", "hybrid": r"היבריד|היברד|hybrid", "electric": r"חשמלי(?!ת חלון)|electric|\bEV\b",
        "petrol": r"בנזין|petrol|gasoline", "diesel": r"דיזל|סולר|diesel"}
BODY = {"suv": r"ג['׳]יפון|קרוסאובר|\bSUV\b|פנאי[\s-]שטח|ג['׳]יפ(?!\s*(?:רנגלר|צ['׳]ירוקי|קומפס|רנגייד|גרנד|אוונג|רנג))(?<!של ג'יפ)",
        "mpv": r"מיני\s?וואן|\bMPV\b", "station": r"סטיישן|station", "hatchback": r"ה[א]?צ['׳]בק|hatchback",
        "sedan": r"סד[א]?ן|sedan", "coupe": r"קופה|coupe", "convertible": r"קבריולט|מכונית פתוחה|convertible", "kombi": r"קומבי"}
BRANDS = {
    "toyota": r"טויוטה|טויטה|טיוטה|toyota", "hyundai": r"יונדאי|יונדאיי|יונדיי|יונאי|hyundai", "kia": r"קיה|קיא|kia", "mazda": r"מאזדה|מזדה|mazda",
    "honda": r"הונדה|honda", "nissan": r"ניסאן|ניסן|nissan", "mitsubishi": r"מיצובישי|מיצובשי|מצובישי|mitsubishi", "subaru": r"סובארו|subaru",
    "suzuki": r"סוזוקי|suzuki", "lexus": r"לקסוס|lexus", "skoda": r"סקודה|סקודא|skoda", "volkswagen": r"פולקסווגן|פולקסוואגן|volkswagen|\bVW\b",
    "seat": r"סיאט|\bseat\b", "cupra": r"קופרה|cupra", "audi": r"אאודי|אודי|audi", "bmw": r"ב\.?מ\.?וו|במוו|\bbmw\b",
    "mini": r"מיני קופר|\bmini\b|מיני (?:cooper|קאנטרימן)", "mercedes": r"מרצדס|מרסדס|mercedes|benz", "porsche": r"פורשה|porsche",
    "opel": r"אופל|opel", "ford": r"פורד|ford", "chevrolet": r"שברולט|chevrolet|chevy", "jeep": r"\bjeep\b|ג['׳]יפ\s*(?:רנגלר|צ['׳]ירוקי|קומפס|רנגייד|גרנד|אוונג)|של ג['׳]יפ",
    "chrysler": r"קרייזלר|chrysler", "dodge": r"דודג['׳]|dodge", "cadillac": r"קאדילאק|קאדילק|cadillac", "tesla": r"טסלה|טסלא|tesla",
    "renault": r"רנו|renault", "dacia": r"דאצ['׳]?יה|dacia", "peugeot": r"פיג['׳]ו|peugeot", "citroen": r"סיטרואן|סיטראון|citro[eë]n",
    "ds": r"\bDS\b|די אס", "fiat": r"פיאט|fiat", "alfa_romeo": r"אלפא רומיאו|אלפא|alfa", "volvo": r"וולבו|וולוו|volvo",
    "polestar": r"פולסטאר|polestar", "land_rover": r"לנד ?רובר|ריינג['׳] רובר|land ?rover|range ?rover", "jaguar": r"יגואר|jaguar",
    "smart": r"סמארט|\bsmart\b", "mg": r"\bMG\b|אם ג['׳]י|מ\.?ג['׳]י", "chery": r"צ['׳]רי|chery", "byd": r"\bBYD\b|בי ווי די|ביואידי",
    "geely": r"ג['׳]ילי|geely", "xpeng": r"אקספנג|xpeng", "zeekr": r"זיקר|zeekr", "leapmotor": r"ליפמוטור|leapmotor",
    "lynk_co": r"לינק אנד קו|lynk", "jaecoo": r"ג['׳]אקו|jaecoo", "omoda": r"אומודה|omoda", "ssangyong": r"סאנגיונג|סאנג יונג|ssangyong",
}
# A model name fills its brand (labeling rule 15). The list holds the models that appear in train or val,
# plus the examples written in rule 15 itself; it was not built from test.
MODELS = {
    "nissan": r"קשקאי|ג['׳]וק|מיקרה", "kia": r"פיקנטו|ריו|סיד|סטוניק|סלטוס", "hyundai": r"i10|i20|אלנטרה|איוניק|קונה",
    "mitsubishi": r"אקליפס|ספייס סטאר|אטראז", "toyota": r"קאמרי|אוריס|יאריס|קורולה|C-?HR|ראב ?4", "suzuki": r"אלטו|ויטרה|סוויפט",
    "seat": r"אטקה", "skoda": r"פאביה", "honda": r"סיוויק", "opel": r"קורסה", "renault": r"קליאו", "subaru": r"אימפרזה",
}
TAG_WORDS = {
    "family": r"משפחת|לילדים|למשפחה|\bfamily\b|\bkids\b", "spacious": r"מרווח|(?<!משפחה )גדול|תא מטען|spacious|\bbig\b|\blarge\b|\broomy\b",
    "compact": r"(?:רכב|אוטו|משהו|מכונית) קטנ?ה?|קטנה|(?<!בין )עירוני|קל לחנות|רכב מיני|משהו מיני|\bcompact\b|\bsmall\b|city car",
    "economical": r"חסכוני|חסחוני|לא שותה|חיסכון בדלק|economical|fuel.efficient|low consumption", "sporty": r"ספורטיבי|(?<!מזגן )(?<!מזגן תקין ו)(?<!מזגן עובד ו)חזק|כיף לנהוג|ספורט|\bsporty\b|fun to drive|powerful",
    "offroad": r"לשטח|(?<!טכנאי )שטח|דרכי עפר|אוף ?רוד|off.?road", "safe": r"בטיחות|בטוח|נהג חדש|נהגת חדשה|\bsafe|new driver",
    "reliable": r"אמין|לא יתקלקל|שלא יתקלקל|בלי תקלות|לא מתקלקל|reliab", "luxury": r"יוקרת|מפנק|פרימיום|luxur|premium",
    "cheap": r"זול|לא יקר|בזול|תקציב נמוך|\bcheap\b|affordable",
}


def extract(text):
    t = words_to_digits(text)
    p = {k: None for k in KEYS}
    p["budget_min"], p["budget_max"] = extract_budget(t)
    p["year_min"], p["year_max"] = extract_years(t)
    p["seats_min"] = extract_seats(text)
    fuel = [k for k, pat in FUEL.items() if find(pat, t)]
    if "plugin_hybrid" in fuel and "hybrid" in fuel and not re.search(r"היבריד[יו]?\s*(?:רגיל|או)", t):
        fuel.remove("hybrid")
    p["fuel"] = fuel or None
    auto, manual = find(r"אוטומט|אטומט|automatic|אוטומטי", t), find(r"ידני|manual", t)
    p["gearbox"] = None if (auto and manual) else ("automatic" if auto else "manual" if manual else None)
    p["body_type"] = [k for k, pat in BODY.items() if find(pat, t)] or None
    brands = [k for k, pat in BRANDS.items() if find(rf"(?<![א-ת])[ובלהמש]?(?:{pat})(?![א-ת])", t)]
    brands += [k for k, pat in MODELS.items() if k not in brands and find(rf"(?<![\wא-ת])[ובלהמש]?(?:{pat})(?![\wא-ת])", t)]
    p["brands"] = brands or None
    p["drive_4x4"] = True if find(r"4\s*[xX×]\s*4|4 על 4|הנעה כפולה|\bAWD\b|\b4WD\b", t) else None
    tags = [k for k, pat in TAG_WORDS.items() if find(pat, t)]
    return {"params": p, "tags": tags}
