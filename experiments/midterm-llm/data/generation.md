# איך נוצרו הנתונים

תוצר של קורס LLM: "תיאור של איך נוצרו הדוגמאות".

## המשימה
קלט: בקשה של קונה רכב יד 2, בעברית חופשית.
פלט: פרופיל קונה בפורמט `JSON`, עם `params` (עשרה שדות) ו-`tags` (עשר תגיות).
המבנה המדויק והערכים המותרים: `schema.json`.

## שלושה מקורות

| המקור | כמה | מי כתב את הבקשות | מי תייג | לאן |
|---|---|---|---|---|
| בקשות אמיתיות (`raw_real/`) | 53 | קונים אמיתיים, בפייסבוק | עומר, ביד | `test` |
| סט סינתטי ראשון (`raw_old/`) | 400, מהן 150 בשימוש | `Gemini` | `Gemini`, ו-100 נבדקו ביד | `train` ו-`val` |
| סט סינתטי שני (`raw_new/`) | 200 | `Gemini`, בסגנון של הבקשות האמיתיות | `Gemini`, בשלב נפרד | `train` ו-`val` |

## הבקשות האמיתיות: `test`
- 53 פוסטים של קונים מקבוצות שונות בפייסבוק, שנאספו ב-13 בדצמבר 2026.
  הקובץ: `raw_real/real_original.jsonl`, עם המזהים `r-01` עד `r-53`.
- הטקסט נשמר כמו שנכתב, כולל שגיאות כתיב, בולטים ואימוג'י.
  פרטים מזהים הוסרו: מספר טלפון הוחלף ב-`[טלפון]`. אין בטקסטים שמות.
- התיוג נעשה ביד, בגיליון `test_labeling.xlsx`, לפי 16 הכללים שב-`labeling_prompt.txt`
  ולפי ההבהרות שבגיליון `rules`: שנה אחת בלבד ממלאת `year_min` וגם `year_max`,
  יצרן שלא ברשימה לא נכנס, ו"חזק" הוא `sporty` רק כשהוא מתאר את הרכב.
- למה המבחן אמיתי: כדי למדוד כמה השיטות מבינות קונים אמיתיים, ולא את הסגנון של המודל שכתב את הנתונים.
- `test` לא משמש לשום בחירה: לא של הוראות, לא של דוגמאות ולא של כללים. בוחרים לפי `val` בלבד.

## הבקשות הסינתטיות: `train` ו-`val`

### למה `Gemini`
`Claude` הוא אחת השיטות שנמדדות. אם הוא היה כותב גם את הפתרונות,
היה לו יתרון לא הוגן, כי הפתרונות היו כתובים בסגנון שלו.
`Gemini` עבד בצ'אט באתר, בלי `API`. המודל: `neon4`, כפי שנבחר בצ'אט.
כל סט נכתב בצ'אט נפרד, באותו מודל.

### הסט הראשון: 400 בקשות (`raw_old/`)
- `Gemini` כתב, באותה תשובה, גם את הבקשה וגם את הפרופיל הנכון שלה, לפי 11 כללי התיוג שבהוראה.
- 8 מנות של 50, ולכל מנה נושא משלה, כדי שיהיה גיוון:

| מנה | הנושא |
|---|---|
| 1 | תמהיל טבעי של הכול |
| 2 | בקשות קצרות, 2 עד 8 מילים, הרבה סלנג |
| 3 | בקשות ארוכות שמספרות סיפור: משפחה, נסיעות, עבודה |
| 4 | מספרים במילים וטווחים של תקציב ושנים |
| 5 | בקשות מעורפלות ובקשות בלי תקציב |
| 6 | ערבוב עברית ואנגלית, שמות יצרנים בשתי השפות, טעויות כתיב, ומלכודות (ג'יפ כסוג רכב לעומת `Jeep`) |
| 7 | פרטים שצריך להתעלם מהם: קילומטראז', יד, צבע, החרגות, לאום |
| 8 | מקרי קצה: 4X4 לעומת "לשטח", היברידי לעומת פלאג-אין, מושבים לעומת "משפחתי" |

- בדיקה אוטומטית: 0 שורות שבורות, 0 ערכים מחוץ לרשימה, 0 בקשות כפולות.
- בדיקה ידנית: גל ועומר עברו על 100 בקשות. 99 פתרונות היו נכונים, ואחד תוקן:
  ב-`b1-17` הקונה כתב "לא חובה 4 על 4", ו-`Gemini` סימן `drive_4x4`. תוקן לריק.
- המנות המקוריות: `raw_old/batch_01.jsonl` עד `batch_08.jsonl`.
  אותן 400 בקשות עם התיקון, בקובץ אחד: `raw_old/old_400_reviewed.jsonl`.

### הסט השני: 200 בקשות (`raw_new/`)
- המטרה: בקשות שנשמעות כמו קונים אמיתיים, כמעט כולן בעברית, עם שמות דגמים ("פיקנטו", "i10"), קצרות ולא מלוטשות.
- 4 סבבים של 50. לפני כל סבב `Gemini` קיבל 10 בקשות אמיתיות כדוגמאות לסגנון, והוראות לסבב (בהמשך).
  הטקסטים: `raw_new/batch_01.jsonl` עד `batch_04.jsonl`, עם המזהים `n-001` עד `n-200`.
- התיוג נעשה בשלב נפרד: `Gemini` קיבל את הבקשות בקבוצות של 50, עם ההוראות שב-`labeling_prompt.txt` (16 כללים).
  הבקשות עם התיוג: `raw_new/gold_01.jsonl` עד `gold_04.jsonl`.
- שלושה תיוגים נכתבו ביד, ומסומנים `human_fixed`:
  `n-027` ("8,000-10,000 ש"ח") ו-`n-159` ("עד 9 אלף"), שבהם התקציב נמוך במיוחד,
  ו-`n-193` ("קמ נמוך עד 30 אלף"), שבו המספר מתאר קילומטראז' ולכן התקציב ריק.
- בדיקה שאין העתקות: לכל בקשה נמדד הדמיון לבקשה האמיתית הכי קרובה (`difflib`, בין 0 ל-1).
  הדמיון הגבוה ביותר הוא 0.65, והעתקה מתחילה בערך מ-0.70. הזוג הדומה ביותר חולק רק תבנית כללית
  ("מחפש רכב X עד N אלף, שנת Y ומעלה").
  23 בקשות עם דמיון של 0.5 ומעלה לא משמשות כדוגמאות בהוראות של המודלים (`few-shot`).

## החלוקה
הסקריפט `make_split.py`, עם `seed` קבוע 42:
1. בוחר באקראי 150 מתוך 400 הבקשות של הסט הראשון.
2. מוסיף את 200 הבקשות של הסט השני.
3. מערבב, ונותן 50 ל-`val` ו-300 ל-`train`.

| הערימה | כמה | סט ראשון | סט שני | מאיפה |
|---|---|---|---|---|
| `train.jsonl` | 300 | 127 | 173 | `make_split.py` |
| `val.jsonl` | 50 | 23 | 27 | `make_split.py` |
| `test.jsonl` | 53 | | | התיוג הידני ב-`test_labeling.xlsx` |

בכל שורה ב-`train` וב-`val` יש: `id`, `text`, `gold`,
`source` (`synthetic_old` לסט הראשון, `synthetic_new` לסט השני)
ו-`gold_source` (`gemini`, או `human_fixed` כשהתיוג נכתב ביד).
בכל שורה ב-`test` יש: `id`, `text`, `gold`.

## ההוראות המלאות ל-`Gemini`: הסט הראשון

### ההוראה הראשית (מנה 1)

```text
You are generating a labeled dataset for an NLP experiment. The task: an Israeli used-car buyer writes a free-text request in Hebrew, and a model must convert it into a structured JSON profile. You will write the buyer requests AND the correct profile ("gold") for each one.

We will work in 8 batches of 50 examples. This message is batch 1. I will send the next batches one by one.

## Output format
Return ONLY one code block containing exactly 50 lines of JSONL, no commentary. Each line:
{"id": "b1-01", "text": "<buyer request in Hebrew>", "gold": {"params": {...}, "tags": [...]}}

"params" ALWAYS contains all 10 keys, in this order:
budget_min, budget_max, year_min, year_max, seats_min, fuel, gearbox, body_type, brands, drive_4x4
A key that the buyer did not mention is null. Never use an empty list in params; use null.
"tags" is always a list (may be empty []).

## Allowed values
- budget_min, budget_max: integer, ILS, 10000-500000
- year_min, year_max: integer, 2000-2026
- seats_min: integer, 2-9
- fuel: list of: petrol, diesel, hybrid, plugin_hybrid, electric
- gearbox: one of: automatic, manual
- body_type: list of: suv, sedan, hatchback, station, mpv, kombi, coupe, convertible
- brands: list of: toyota, hyundai, kia, mazda, honda, nissan, mitsubishi, subaru, suzuki, lexus, skoda, volkswagen, seat, cupra, audi, bmw, mini, mercedes, porsche, opel, ford, chevrolet, jeep, chrysler, dodge, cadillac, tesla, renault, dacia, peugeot, citroen, ds, fiat, alfa_romeo, volvo, polestar, land_rover, jaguar, smart, mg, chery, byd, geely, xpeng, zeekr, leapmotor, lynk_co, jaecoo, omoda, ssangyong
- drive_4x4: true or null
- tags: list of: family, spacious, compact, economical, sporty, offroad, safe, reliable, luxury, cheap

## Labeling rules (the gold must follow these exactly)
1. Params only from what the buyer states explicitly. Never infer a param from a vague word.
   "משפחתי" -> tag family, NOT seats_min. "7 מקומות" -> seats_min 7.
2. Tags only when the buyer expresses that wish. Never infer a tag from a param.
   family: משפחתי, לילדים, למשפחה גדולה | spacious: מרווח, גדול, תא מטען גדול | compact: קטן, עירוני, קל לחנות, רכב מיני | economical: חסכוני, לא שותה דלק | sporty: חזק, ספורטיבי, כיף לנהוג | offroad: לשטח, טיולים בשטח | safe: בטיחותי, לנהג חדש | reliable: אמין, שלא יתקלקל | luxury: יוקרתי, מפנק | cheap: זול, לא יקר, משהו בזול
3. Money: thousands are implicit in price talk. "עד 80", "שמונים אלף", "80K", "80 א'" -> 80000. "מאה וחמישים" -> 150000.
   "עד X" / "מקסימום X" / "בסביבות X" -> budget_max X. "לפחות X" / "מעל X" -> budget_min X. "בין X ל-Y" -> budget_min X, budget_max Y.
4. Years: the current year is 2026. "משנת 2018 ומעלה" -> year_min 2018. "לא יותר מבן 5" -> year_min 2021. "לא חדש מ-2022" -> year_max 2022. "2018 עד 2020" -> year_min 2018, year_max 2020.
5. Fuel: "היברידי" -> hybrid (not plugin_hybrid). "פלאג אין" -> plugin_hybrid. "חשמלי" -> electric. "בנזין" -> petrol. "דיזל"/"סולר" -> diesel. Several -> a list.
6. Gearbox: "אוטומט" -> automatic. "ידני"/"גיר ידני" -> manual.
7. Body: "ג'יפ"/"ג'יפון"/"קרוסאובר"/"SUV" as a TYPE -> suv. "מיניוואן" -> mpv. "סטיישן" -> station. "האצ'בק" -> hatchback. "סדאן" -> sedan. "קופה" -> coupe. "קבריולט"/"מכונית פתוחה" -> convertible. A sunroof ("גג נפתח") is NOT convertible; ignore it.
8. Brand vs type traps: "ג'יפ" as slang for SUV -> body suv; "Jeep" / "ג'יפ רנגלר" / "של ג'יפ" -> brands jeep. "רכב מיני" -> tag compact; "מיני קופר" / "Mini" -> brands mini.
9. Brands only when named explicitly, in any spelling or language ("Toyota", "טויוטה", "טויטה" -> toyota). Nationality ("יפני", "קוריאני") is NOT a brand; ignore it.
10. "4X4" / "4 על 4" / "הנעה כפולה" / "AWD" -> drive_4x4 true. "לשטח" alone -> tag offroad only.
11. Ignore everything that is not in the schema: mileage (קילומטראז'), owners (יד), color, exclusions ("לא סיני", "לא דיזל"), sunroof, insurance, etc. Never put an excluded value in a list.

## How to write each example
- FIRST decide the target profile, THEN write a request that expresses exactly that profile, and nothing else that the schema would capture.
- Requests must sound like real Israeli buyers: WhatsApp messages, forum posts, a message to a friend who knows cars. Vary the writer: men, women, couples, students, parents, retirees, new drivers, different regions. Vary register and vocabulary. Do not repeat phrasing.
- Across the whole dataset aim for roughly: 30% with no budget, 15% with a range (budget or years), 25% with numbers written in words, 20% mixing Hebrew and English, 20% vague requests (mostly tags, few params), 15% with irrelevant details (mileage, owners, color, exclusions), 10% with typos.

## Three correct examples (do not copy them)
{"id": "ex-1", "text": "מחפש ג'יפון אוטומט עד שמונים אלף, משהו משפחתי לשלושה ילדים", "gold": {"params": {"budget_min": null, "budget_max": 80000, "year_min": null, "year_max": null, "seats_min": null, "fuel": null, "gearbox": "automatic", "body_type": ["suv"], "brands": null, "drive_4x4": null}, "tags": ["family"]}}
{"id": "ex-2", "text": "Hi, need a hybrid טויוטה או קיה, משנת 2019 ומעלה, בין 90 ל-120 אלף", "gold": {"params": {"budget_min": 90000, "budget_max": 120000, "year_min": 2019, "year_max": null, "seats_min": null, "fuel": ["hybrid"], "gearbox": null, "body_type": null, "brands": ["toyota", "kia"], "drive_4x4": null}, "tags": []}}
{"id": "ex-3", "text": "רכב קטן וחסכוני לעיר, לא אכפת לי מהשנה, יד ראשונה עדיף", "gold": {"params": {"budget_min": null, "budget_max": null, "year_min": null, "year_max": null, "seats_min": null, "fuel": null, "gearbox": null, "body_type": null, "brands": null, "drive_4x4": null}, "tags": ["compact", "economical"]}}

## Batch 1 focus
Mixed: a natural spread of everything above. ids b1-01 to b1-50.
```

### ההודעות של מנות 2 עד 8

```text
Batch 2. Same rules and format. Focus: SHORT requests (2-8 words), lots of slang. Still follow the dataset-wide percentages as much as possible. Do not repeat earlier requests. ids b2-01 to b2-50.
```
```text
Batch 3. Same rules and format. Focus: LONG requests (2-5 sentences) that tell a story: family situation, commute, work, hobbies, past car. Do not repeat earlier requests. ids b3-01 to b3-50.
```
```text
Batch 4. Same rules and format. Focus: numbers in words and ranges (budget and years), including "בסביבות", "בין... ל...", "לא יותר מבן...". Do not repeat earlier requests. ids b4-01 to b4-50.
```
```text
Batch 5. Same rules and format. Focus: vague requests and requests with no budget at all. Many examples should have mostly tags and few or no params. Do not repeat earlier requests. ids b5-01 to b5-50.
```
```text
Batch 6. Same rules and format. Focus: Hebrew-English mixing, brand names in both languages and misspelled, and typos. Include the brand/type traps (ג'יפ vs Jeep, רכב מיני vs Mini). Do not repeat earlier requests. ids b6-01 to b6-50.
```
```text
Batch 7. Same rules and format. Focus: requests full of irrelevant details that must be ignored: mileage, owners, color, exclusions, nationality, sunroof. Do not repeat earlier requests. ids b7-01 to b7-50.
```
```text
Batch 8. Same rules and format. Focus: mixed, like batch 1, plus edge cases: 4X4 vs "לשטח", hybrid vs plug-in, seats vs "משפחתי", several brands, several body types. Do not repeat earlier requests. ids b8-01 to b8-50.
```

## ההוראות המלאות ל-`Gemini`: הסט השני

לפני כל סבב `Gemini` קיבל גם 10 בקשות אמיתיות כדוגמאות לסגנון.

### סבב 1 (`n-001` עד `n-050`)

```text
כדי שזה ייראה כמו דאטה אמיתי לגמרי מפייסבוק ומוואטסאפ, צריך לשבור את המבנה: לערבב סגנונות כתיבה (קצר ועצבני, חופר ומפורט, עולים חדשים באנגלית, סלנג, שגיאות כתיב קלות, שאלות התייעצות, אילוצים מהחיים כמו גובה נהג, חניה בפלורנטין או כלב גדול) — ולייצר בנגלות קטנות של 50 כדי שהאיכות לא תישחק.
```

### סבב 2 (`n-051` עד `n-100`)
בקשה לסבב נוסף, בלי הוראות חדשות.

### סבב 3 (`n-101` עד `n-150`)

```text
לפני הנגלות הבאות, שלושה תיקונים כדי שזה יתאים לפוסטים האמיתיים:
1. בערך שליש מהבקשות צריכות להזכיר דגמים ספציפיים, כמו שאנשים באמת כותבים: "פיקנטו", "i10", "יאריס", "סלטוס", "קורולה", לפעמים בלי שם היצרן ולפעמים בכתיב שגוי.
2. כמעט הכל בעברית. לכל היותר 2-3 בקשות באנגלית בכל נגלה.
3. פחות מלוטש: יותר בקשות קצרות (5-15 מילים), בלי פיסוק, עם שגיאות כתיב ונקודות במקום פסיקים, כמו "ליסוע", "קילומטראג'", "האצבאק".
אל תחזור על נושאים ותבניות מהנגלה הקודמת.
```

### סבב 4 (`n-151` עד `n-200`)

```text
בנגלה הזאת: אורכים מעורבים (חלק משפט אחד, חלק 3-4 משפטים), פתיחות שונות (לא רק "מחפש/ת"), ושגיאות כתיב משלך ולא אלה שנתתי כדוגמה.

4. אל תחזור על המצבים מהנגלות הקודמות (כיסא גלגלים, 3 ילדים מאחור, טנדר לעסק, קבריולט לסופ"ש, חייל, SUV יוקרתי חשמלי). תמציא מצבים חדשים.
```

### התיוג
ההוראות המלאות: `labeling_prompt.txt`.
