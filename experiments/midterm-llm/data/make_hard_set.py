"""The hard test set: 50 requests written by Claude (Claude Code, Opus 5.5), not by Gemini.

Written in one go, committed before any approach ran on them, and the rules were
not changed afterwards. The style deliberately differs from the Gemini data:
model names instead of brands, other number formats, traps (the year of the
current car, yearly mileage, "לא רוצה ג'יפ"), and tags that are only implied.
The gold follows the same written rules as the prompt (midterm_lib.SYSTEM_PROMPT),
with one reading made explicit: a car model name names its brand ("קורולה" -> toyota).

Run: python data/make_hard_set.py  -> data/test_hard.jsonl and data/test_hard_review.xlsx
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from midterm_lib import KEYS  # noqa: E402

# (text, params that are not null, tags)
ITEMS = [
    ("שלום, אני מחפש קורולה היברידית, משהו מ-2019-2020, יש לי בערך 85",
     {"budget_max": 85000, "year_min": 2019, "year_max": 2020, "fuel": ["hybrid"], "brands": ["toyota"]}, []),
    ("אחי תעזור לי, צריך אוטו לעבודה, נוסע 150 ק\"מ ביום, שיהיה חסכוני בדלק, לא משנה לי השאר",
     {}, ["economical"]),
    ("רוצה טסלה מודל 3 או משהו דומה, עד 120 בערך",
     {"budget_max": 120000, "brands": ["tesla"]}, []),
    ("מחפשת רכב שבעה מושבים לשלושה ילדים + סבתא 😅 עד 130 אש\"ח",
     {"budget_max": 130000, "seats_min": 7}, ["family"]),
    ("אוטו ראשון לבן שלי, הוא רק הוציא רישיון. משהו קטן ובטוח",
     {}, ["compact", "safe"]),
    ("Looking for a used Mazda 3 or Civic, automatic, under 70k shekels, 2018+",
     {"budget_max": 70000, "year_min": 2018, "gearbox": "automatic", "brands": ["mazda", "honda"]}, []),
    ("יש לי 60 אלף מזומן ועוד אפשר לקחת הלוואה של 20, כלומר סה\"כ 80. מה שווה לקנות?",
     {"budget_max": 80000}, []),
    ("רכב שנוח לנסיעות ארוכות לאילת, עם תא מטען שאפשר להכניס בו ציוד קמפינג",
     {}, ["spacious"]),
    ("ג'יפון קוריאני, ספורטאז' או טוסון, 2021 ומעלה, תקציב עד 140",
     {"budget_max": 140000, "year_min": 2021, "body_type": ["suv"], "brands": ["kia", "hyundai"]}, []),
    ("לא בא לי על סיני. משהו יפני אמין, גיר אוטומטי, עד 70 אלף",
     {"budget_max": 70000, "gearbox": "automatic"}, ["reliable"]),
    ("צריך מסחרית לעסק, קאדי או ברלינגו, דיזל",
     {"fuel": ["diesel"], "brands": ["volkswagen", "citroen"]}, []),
    ("מה אתם ממליצים לזוג צעיר עם תינוק בדרך? תקציב של בערך 100-110",
     {"budget_min": 100000, "budget_max": 110000}, ["family"]),
    ("בא לי משהו כיפי לנהוג, קבריולט קטן לקיץ, לא חייב חדש",
     {"body_type": ["convertible"]}, ["sporty", "compact"]),
    ("Hybrid or plug-in, must have 7 seats, max budget 160K, no older than 2022",
     {"budget_max": 160000, "year_min": 2022, "seats_min": 7, "fuel": ["hybrid", "plugin_hybrid"]}, []),
    ("יש לי אוקטביה 2014 ואני רוצה להחליף למשהו חדש יותר באותו סגנון, סטיישן, עד 95",
     {"budget_max": 95000, "body_type": ["station"]}, []),
    ("תקציב מקסימלי 75 אלף ש\"ח, שנתון 2017 ומעלה, ק\"מ עד 100 אלף, יד שנייה מקסימום",
     {"budget_max": 75000, "year_min": 2017}, []),
    ("צריכה אוטו עירוני, חנייה זה סיוט אצלנו בגבעתיים",
     {}, ["compact"]),
    ("חשמלי בלבד!!! עד 150, עדיף ג'ילי או BYD או אפילו טסלה יד שנייה",
     {"budget_max": 150000, "fuel": ["electric"], "brands": ["geely", "byd", "tesla"]}, []),
    ("ארבע על ארבע אמיתי, לשטח ולגולן, משנת 2015 עד 2019",
     {"year_min": 2015, "year_max": 2019, "drive_4x4": True}, ["offroad"]),
    ("מאזדה CX5 או ראב4, בנזין, אוטומט, תקציב בסביבות ה-120",
     {"budget_max": 120000, "fuel": ["petrol"], "gearbox": "automatic", "brands": ["mazda", "toyota"]}, []),
    ("אני בן 70, רוצה רכב גבוה שקל לעלות ולרדת ממנו, אוטומט כמובן",
     {"gearbox": "automatic"}, []),
    ("Need a cheap reliable car for uni, max 30k, any brand, manual is fine",
     {"budget_max": 30000}, ["cheap", "reliable"]),
    ("עד 45 אלף, הכי חדש שאפשר, חסכוני",
     {"budget_max": 45000}, ["economical"]),
    ("מחפש פיג'ו 3008 או סיטרואן C5 איירקרוס, דיזל, לא לפני 2018",
     {"year_min": 2018, "fuel": ["diesel"], "brands": ["peugeot", "citroen"]}, []),
    ("יש לנו כלב גדול ושני ילדים, צריך הרבה מקום. מיניוואן או סטיישן. עד 110.",
     {"budget_max": 110000, "body_type": ["mpv", "station"]}, ["family", "spacious"]),
    ("בלי דיזל ובלי חשמלי, רק בנזין רגיל. עד 4 שנים על הכביש",
     {"year_min": 2022, "fuel": ["petrol"]}, []),
    ("מכונית יוקרה גרמנית, אאודי A6 או ב.מ.וו סדרה 5, עד 280",
     {"budget_max": 280000, "brands": ["audi", "bmw"]}, ["luxury"]),
    ("משהו שלא שותה דלק, היברידי זה הכי טוב, אני נוהג 40 אלף ק\"מ בשנה",
     {"fuel": ["hybrid"]}, ["economical"]),
    ("יונדאי i30 או קיה סיד, אוטומט, עד 60 אלף, 2018 פלוס",
     {"budget_max": 60000, "year_min": 2018, "gearbox": "automatic", "brands": ["hyundai", "kia"]}, []),
    ("כמה עולה בכלל רכב משפחתי טוב? אני מתחיל לחפש, אין לי תקציב מוגדר",
     {}, ["family"]),
    ("בת זוגי נוהגת רק על אוטומט ואני רק על ידני חחח, נלך על אוטומט. ג'יפון עד 90",
     {"budget_max": 90000, "gearbox": "automatic", "body_type": ["suv"]}, []),
    ("רוצה את הקטנה של טויוטה, יאריס או אייגו, משהו זול לתחזוקה",
     {"brands": ["toyota"]}, ["compact", "cheap"]),
    ("סקודה סופרב משנת 2020, עד 150 אלף ק\"מ, מחיר עד 115",
     {"budget_max": 115000, "year_min": 2020, "brands": ["skoda"]}, []),
    ("Electric SUV with good range, Kia EV6 or Hyundai Ioniq 5, up to 190K, 2022 onwards",
     {"budget_max": 190000, "year_min": 2022, "fuel": ["electric"], "body_type": ["suv"], "brands": ["kia", "hyundai"]}, []),
    ("שלום, מחפשת רכב בטוח לבת שלי, שיהיה עם מערכות בטיחות, אוטומט, מקסימום 55",
     {"budget_max": 55000, "gearbox": "automatic"}, ["safe"]),
    ("צריך רכב שיכול לגרור עגלה עם סירה, משהו חזק עם מנוע גדול, דיזל",
     {"fuel": ["diesel"]}, ["sporty"]),
    ("לא רוצה ג'יפ, רק סדאן נמוכה ונוחה, טויוטה קאמרי או הונדה אקורד",
     {"body_type": ["sedan"], "brands": ["toyota", "honda"]}, []),
    ("יש לי תקציב של 50 עד 65 אלף ואני גר בירושלים עם עליות",
     {"budget_min": 50000, "budget_max": 65000}, []),
    ("MG ZS EV או אוואטר? לא בטוח. משהו חשמלי זול, עד 100",
     {"budget_max": 100000, "fuel": ["electric"], "brands": ["mg"]}, ["cheap"]),
    ("רכב לאמא שלי, היא נוסעת רק לסופר ולקופת חולים, קטן ואוטומטי, לא יקר",
     {"gearbox": "automatic"}, ["compact", "cheap"]),
    ("מחפש פרימיום אבל לא מטורף, לקסוס או וולוו, יד ראשונה, היברידי, 2020-2022",
     {"year_min": 2020, "year_max": 2022, "fuel": ["hybrid"], "brands": ["lexus", "volvo"]}, ["luxury"]),
    ("צריך 8 מקומות!!! משפחה של 7 + חבר של הילדים תמיד בא איתנו",
     {"seats_min": 8}, ["family"]),
    ("אין לי מושג ברכבים. משהו פשוט שעובד ולא מתקלקל",
     {}, ["reliable"]),
    ("פנאי שטח קומפקטי, סוזוקי ויטרה או ניסאן ג'וק, אוטומט, עד 85 אלף, 2019 והלאה",
     {"budget_max": 85000, "year_min": 2019, "gearbox": "automatic", "body_type": ["suv"], "brands": ["suzuki", "nissan"]}, ["compact"]),
    ("קנינו בית במושב ויש דרכי עפר, צריך משהו גבוה שיעבור בבוץ, לא חייב 4X4",
     {}, ["offroad"]),
    ("מחפש רכב ספורט, מרצדס C קופה או ב.מ.וו סדרה 4, לא משנה השנה, עד 200",
     {"budget_max": 200000, "body_type": ["coupe"], "brands": ["mercedes", "bmw"]}, ["sporty"]),
    ("רוצה פלאג אין כי יש לי עמדת טעינה בעבודה, אבל לפעמים נוסע רחוק. תקציב 130-150",
     {"budget_min": 130000, "budget_max": 150000, "fuel": ["plugin_hybrid"]}, []),
    ("רכב מיני לעיר, חשמלית אם אפשר, עד 70",
     {"budget_max": 70000, "fuel": ["electric"]}, ["compact"]),
    ("שני ילדים, נסיעות לצפון כל סופ\"ש, ג'יפ גדול ואמין, עד 170, דיזל או היברידי",
     {"budget_max": 170000, "fuel": ["diesel", "hybrid"], "body_type": ["suv"]}, ["family", "spacious", "reliable"]),
    ("רוצה משהו כמו הסיד שלי אבל חדש יותר, אוטומטי, עד 80 אלף, ללא תאונות, צבע לבן",
     {"budget_max": 80000, "gearbox": "automatic"}, []),
]


def main():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from midterm_lib import parse_output

    rows = []
    for i, (text, params, tags) in enumerate(ITEMS, 1):
        gold = {"params": {k: params.get(k) for k in KEYS}, "tags": tags}
        _, ok = parse_output(json.dumps(gold))
        assert ok, text
        rows.append({"id": f"h-{i:02d}", "text": text, "gold": gold, "gold_source": "claude_written"})
    assert len(rows) == 50 and len({r["text"] for r in rows}) == 50
    with open(HERE / "test_hard.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    review = HERE / "test_hard_review.xlsx"
    if review.exists():
        print("review file exists, not overwritten")
        return
    cell = lambda v: "" if v is None else ", ".join(v) if isinstance(v, list) else "true" if v is True else v
    wb = Workbook()
    ws = wb.active
    ws.title = "בדיקה"
    ws.sheet_view.rightToLeft = True
    ws.append(["id", "text", *KEYS, "tags", "status", "comment"])
    for r in rows:
        ws.append([r["id"], r["text"], *[cell(r["gold"]["params"][k]) for k in KEYS], cell(r["gold"]["tags"]), "", ""])
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 7, 60
    for c in ws[1]:
        c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="DDEBF7")
    for row in ws.iter_rows(min_row=2):
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    wb.save(review)
    print("written test_hard.jsonl and test_hard_review.xlsx")


if __name__ == "__main__":
    main()
