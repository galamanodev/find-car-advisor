# איך הדוגמאות נוצרו

תוצר של קורס LLM: "תיאור של איך נוצרו הדוגמאות". הקבצים עצמם: `train.jsonl`, `val.jsonl` ו-`test.jsonl` בתיקייה הזו.

## המשימה
קלט: בקשה של קונה רכב יד 2, בעברית חופשית.
פלט: פרופיל קונה לדגם בפורמט `JSON`, עם `params` (עשרה שדות) ו-`tags` (עשר תגיות).
המבנה המדויק והערכים המותרים: `schema.json`.

## מי כתב את הדוגמאות
- `Gemini`, בצ'אט באתר, בלי `API`. המודל: `neon4`, כפי שנבחר בצ'אט.
- התאריך: 13 בדצמבר 2026.
- `Gemini` כתב גם את הבקשות וגם את הפרופיל הנכון לכל בקשה.
- למה `Gemini` ולא `Claude`: `Claude` הוא אחת הגישות שנבחנות. אם הוא היה כותב גם את הפתרונות,
  היה לו יתרון לא הוגן, כי הפתרונות היו כתובים בסגנון שלו.

## התהליך
1. הוראה ראשית אחת, שמגדירה את המבנה, הערכים המותרים, כללי התיוג והגיוון. היא יצרה את מנה 1.
2. שבע הודעות קצרות, אחת לכל מנה, באותו צ'אט. לכל מנה נושא משלה.
3. כל מנה: 50 שורות `JSONL`, שהועתקו לקובץ `raw/batch_0N.jsonl`.
4. המחברת `notebooks/01_generate_data.ipynb` בודקת כל שורה מול `schema.json`, מחפשת כפילויות ופתרונות חשודים, ומחלקת.

למה במנות: תשובה אחת של `Gemini` לא יכולה להכיל 400 שורות, ובתשובות ארוכות מאוד הוא מתחיל לחזור על עצמו.
נושא שונה לכל מנה שומר על גיוון.

| מנה | הנושא |
|---|---|
| 1 | תמהיל טבעי של הכל |
| 2 | בקשות קצרות, 2 עד 8 מילים, הרבה סלנג |
| 3 | בקשות ארוכות שמספרות סיפור: משפחה, נסיעות, עבודה |
| 4 | מספרים במילים וטווחים של תקציב ושנים |
| 5 | בקשות מעורפלות ובקשות בלי תקציב |
| 6 | ערבוב עברית ואנגלית, שמות יצרנים בשתי השפות, טעויות כתיב, ומלכודות (ג'יפ כסוג רכב לעומת `Jeep`, רכב מיני לעומת `Mini`) |
| 7 | פרטים לא רלוונטיים שצריך להתעלם מהם: קילומטראז', יד, צבע, החרגות, לאום |
| 8 | תמהיל, ומקרי קצה: 4X4 לעומת "לשטח", היברידי לעומת פלאג-אין, מושבים לעומת "משפחתי" |

## הכמויות והחלוקה
- 400 בקשות: 8 מנות של 50.
- חלוקה: 250 ל-`train`, 50 ל-`val`, 100 ל-`test`.
- החלוקה לפי מנות: מכל מנה נכנס חלק יחסי לכל ערימה, כדי שכל סוגי הבקשות יופיעו בכל ערימה.
- `seed` קבוע: 42. כל הרצה של המחברת נותנת את אותה חלוקה.
- `test` לא משמש לבחירת הוראות או דוגמאות. בוחרים לפי `val` בלבד.

## הבדיקה האוטומטית
- 400 שורות, 0 שורות `JSON` שבורות, 0 ערכים מחוץ לרשימה או לטווח, 0 מזהים או בקשות כפולים.
- חיפוש פתרונות חשודים לפי מילות מפתח: 9 התאמות. כמעט כולן נכונות לפי הכללים,
  למשל "לא היברידי" הוא החרגה, ולכן הדלק ריק. מקרה גבולי אחד: `b3-18`.

## הבדיקה הידנית של `test`
- גל ועומר עברו ביחד על כל 100 השורות, בקובץ `test_review.xlsx`.
- בכל שורה: `ok` אם נכון, או תיקון בתא ו-`fixed`.
- המחברת 01 קוראת את הקובץ, בודקת את התיקונים, וכותבת מחדש את `test.jsonl`.
  כל שורה מקבלת `gold_source`: ‏`gemini`, או `human_fixed`.

### התוצאה
- **99 מתוך 100 פתרונות של `Gemini` היו נכונים לפי הכללים. אחד תוקן.**
- התיקון, `b1-17`: הקונה כתב "לא חובה 4 על 4", ו-`Gemini` סימן `drive_4x4` כ-`true`.
  הוא נתפס במילים "4 על 4" ופספס את השלילה. תוקן לריק.
- הערה בלי תיקון, `b3-11`: "ג'יפ רנגלר" נשמר כיצרן `jeep`, והדגם רנגלר הולך לאיבוד. אין במבנה שדה לדגם.

### שאלות שעלו בבדיקה, והתשובה לפי הכללים
- לאום ("יפני") והחרגה ("לא סיני"): לא נכנסים לשום שדה.
- "בסביבות 70 אלף": `budget_max` של 70000.
- "עדיף סובארו": נכנס ל-`brands`. אין הבדל בין "חובה" ל"עדיף". רק שלילה משאירה שדה ריק.
- "אוטו קטן": תגית `compact`, ולא `body_type`.
- "מיני קופר": היצרן `mini`. "רכב מיני": תגית `compact`.
- "קרוסאובר": `suv`, כמו פנאי-שטח במאגר.
- "גג נפתח": לא נכנס לשום שדה, והוא לא `convertible`.
- ויתור ("לא צריכה הרבה מקום", "לא חובה"): לא ממלא שדה ולא מוסיף תגית.

## המבחן הקשה
50 בקשות נוספות, שלא נכתבו על ידי `Gemini`: `Claude` (`Claude Code`, `Opus 5.5`) כתב אותן, ואת הפתרונות שלהן, בסגנון שונה בכוונה.
הבקשות והפתרונות נמצאים בקוד ב-`make_hard_set.py`, והקובץ שנוצר הוא `test_hard.jsonl`.
הוא נשמר בקומיט לפני שאף גישה רצה עליו. הפתרונות עוקבים אחרי אותם כללים, עם קריאה אחת שנכתבה במפורש: שם של דגם הוא שם של היצרן שלו ("קורולה" ← `toyota`).

## ההוראות המלאות ל-`Gemini`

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
