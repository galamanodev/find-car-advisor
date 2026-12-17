# Plan: טעינת נתונים

Spec: [spec.md](spec.md)

## Approach

### איפה הקוד
הכול ברכיב טעינת הנתונים, בתיקייה `src/data_loading/`, כי לפי `docs/architecture.md`
הוא זה שקורא את הקבצים הגולמיים, מנקה אותם ומחשב את המחיר המשוער.

| קובץ | מה יש בו | מתי רץ |
|---|---|---|
| `src/data_loading/build_models.py` | מוריד מ-`data.gov.il` ובונה את מאגר הדגמים | פעם אחת, במחשב של מפתח |
| `src/data_loading/build_spellings.py` | מבקש מ-`Claude` את הכתיבים של כל דגם ויצרן | פעם אחת, במחשב של מפתח |
| `src/data_loading/prepare_listings.py` | מנקה את המודעות שגל ועומר אספו, ואומר מה עוד חסר | בכל פעם שמוסיפים מודעות |
| `src/data_loading/loader.py` | טוען תיקיית נתונים, מוחק טלפונים ומחבר שמות נקיים | בכל פעם שהאפליקציה עולה |

התוצרים נשמרים בתיקייה `data/real/`:
- `models.json`: מאגר הדגמים, בשמות של `data.gov.il`.
- `spellings.json`: המילון. לכל דגם ולכל יצרן, שם נקי וכל הכתיבים.
- `collected_listings.json`: המודעות שאספנו אחרי ניקוי, עם הקישורים לתמונות ביד 2.
- `listings.json` ותיקייה `images/`: המודעות והתמונות המטושטשות.

### איך זה עובד
- החישובים בסקריפטים, כמו המחיר, בחירת הגרסה הנפוצה והתרגום לערכים של `schema.json`,
  הם פונקציות קטנות שנבדקות על נתונים קטנים שכתבנו בבדיקה. ההורדה עצמה לא נבדקת אוטומטית,
  כי הבדיקות רצות בלי אינטרנט.
- `Claude` בבדיקות של המילון מוחלף בתחליף שמחזיר תשובה קבועה, כמו בשאר הפרויקט.
- השם הנקי של הדגם מגיע מהמילון, ולא מ-`models.json`. הטעינה מחברת ביניהם.
  כך מאגר הדגמים נבנה מחדש מ-`data.gov.il` בלי לגעת במילון שבדקנו ביד.
  גם ל-`data/sample/` נוסיף מילון קטן, כדי שהבדיקות של הקוד ימשיכו לרוץ על נתוני הדוגמה.
- מספר הרכבים על הכביש מגיע ממאגר שלישי ב-`data.gov.il`, "כמויות כלי רכב לפי תוצר, דגם ושנת יצור".
  שלושת המאגרים מתחברים לפי קוד יצרן, קוד דגם ושנה.
- במאגר הממשלתי לאותו דגם יש כמה שמות מסחריים, כמו `COROLLA` ו-`COROLLA HSD SDN`.
  גל ועומר החליטו לאחד אותם בטבלה בקוד, `MODEL_NAME_MERGES`, כי קונה חושב על "קורולה 2019".
  החיסרון: הנתונים הטכניים לקוחים מהגרסה הנפוצה ביותר, אז קורולה משנה שרוב הגרסאות שלה היברידיות מסומנת כהיברידית.
- השדה `trim` של דגם מקבל את רמת הגימור של הגרסה הנפוצה ביותר, שממנה נלקחו הנתונים הטכניים.
- אחוז ירידת הערך הוא קבוע אחד בקוד, `0.88`, עם הסבר.
- הספרייה `anthropic` נכנסת ל-`requirements-dev.txt`, כי רק הסקריפט של המילון צריך אותה.
- גל ועומר אוספים את המודעות בעצמם, לקבצים, במקום לשלוח קישורים אחד אחד.
  `prepare_listings.py` מוחק כפילויות, מנקה את שם הדגם, מרוקן "כל הארץ", ומוריד מודעה עם תשלום חודשי במקום מחיר.
  כל שאר המודעות נשארות, גם יותר מ-5 לדגם. גל ועומר החליטו.
- אחרי שגל ועומר עברו על התמונות, `collected_listings.json` הוא המקור: הוא שומר את סימוני הנזק,
  ובלי התמונות שהם מחקו. מודעות חדשות מצרפים בהרצה של `prepare_listings.py` על הקובץ הזה ועל הקובץ החדש.
- הטבלה `YAD2_MODEL_NAMES` ב-`prepare_listings.py` זמנית. במשימה 2 המילון מחליף אותה, והיא נמחקת.
- טלפון בטקסט של מוכר נמחק פעמיים, באותה פונקציה: כשמחלצים את המודעה, לפני שהיא נשמרת בריפו,
  ושוב בטעינה. כך טלפון לא מגיע לריפו הציבורי, גם אם פספסנו אותו בחילוץ.
- התמונות והטשטוש נעשו פעם אחת, במחשב של עומר, ורק התמונות המטושטשות נשמרות בריפו.
  התמונות ירדו לתיקייה זמנית שלא נכנסת ל-`git`, וגל ועומר סימנו בה נזק.
  הטשטוש: מודל מוכן לזיהוי לוחיות בפורמט `ONNX`, שגל ועומר בחרו כי הוא קל. הוא חיפש גם ברבעים של התמונה,
  כדי למצוא לוחיות קטנות ברקע, וטשטש גם את המסגרת, שעליה לפעמים טלפון של סוכנות. התמונות הוקטנו, כדי שהריפו לא יגדל.
  אחרי המעבר הידני, הכלים, התמונות הלא מטושטשות והמודל נמחקים. גל ועומר החליטו, כי הפרויקט לימודי ואין צורך לטשטש שוב.

### הבדיקות
- הבדיקות של הקוד רצות על נתוני הדוגמה, כמו היום.
- קובץ בדיקה חדש, `tests/data_loading/test_real_data.py`, טוען את `data/real/` מהריפו
  ובודק את מה שאפשר לבדוק בקוד: מספר הדגמים והמודעות, המילון, והקשר בין מודעה לדגם.

### הסדר
מאגר הדגמים ראשון, כי כל השאר תלוי בו: המילון נבנה מהדגמים, והמודעות נאספות לפי 10 הדגמים הנפוצים.
מיד אחריו מנסים מודעה אחת מיד 2. אם יד 2 חוסמים, נגלה את זה לפני שבנינו את כל השאר.

## Tasks

### Task 1: מאגר הדגמים מ-`data.gov.il`

- Acceptance criteria: (1, 2, 3, 11)
  - `data/real/models.json` נבנה מהסקריפט, ויש בו 30 דגמים, עם רשומה לכל שנה שיש בה רכבים על הכביש ומחיר.
  - המחיר המשוער מחושב לפי הנוסחה באפיון, ומעוגל ל-100 ₪.
  - הנתונים הטכניים מהגרסה הנפוצה ביותר, ומתורגמים לפי `schema.json`. ערך בלי תרגום עוצר את הסקריפט.
  - שנה בלי מחיר או בלי רכבים לא נכנסת. גרסה עם מחיר 0 לא נכנסת לממוצע.
- Test that proves it: בדיקות יחידה לכל אחד מהחישובים, על נתונים קטנים.
  ובדיקה שטוענת את `data/real/models.json` ובודקת 30 דגמים, וכל רשומה עוברת את `CarModel`.
- Files: `src/data_loading/build_models.py`, `data/real/models.json`,
  `tests/data_loading/test_build_models.py`, `tests/data_loading/test_real_data.py`
- Depends on: כלום

נקודת עצירה: גל ועומר רואים את רשימת 30 הדגמים ואת 10 הנפוצים.
אחר כך הם שולחים קישור אחד מיד 2, כדי לבדוק שהחילוץ בדפדפן המובנה עובד.

### Task 2: מילון הכתיבים, והשם הנקי של כל דגם

- Acceptance criteria: (4, 5, 11)
  - `data/real/spellings.json` נבנה מהסקריפט, ונשמר רק אחרי שגל ועומר עברו עליו ותיקנו.
  - לכל דגם ויצרן יש שם נקי בעברית, ולפחות כתיב אחד בעברית ואחד באנגלית.
  - אין כתיב ששייך לשני דגמים.
  - בכל טקסט ב-`experiments/midterm-llm/data/raw_real/` שמזכיר דגם מהמאגר, מופיע אחד הכתיבים שלו.
  - הטעינה נותנת לכל דגם את השם הנקי שלו מהמילון.
  - `prepare_listings.py` מוצא את הדגם של מודעה לפי המילון, והטבלה הזמנית `YAD2_MODEL_NAMES` נמחקת.
- Test that proves it: בדיקות יחידה לסקריפט, עם תחליף ל-`Claude`, ובדיקה שכתיב כפול נכשל.
  בדיקות על `spellings.json` השמור: השדות, אין כפילויות, והטקסטים של הניסוי.
- Files: `src/data_loading/build_spellings.py`, `src/data_loading/loader.py`, `data/real/spellings.json`,
  `data/sample/spellings.json`, `requirements-dev.txt`, `tests/data_loading/`
- Depends on: 1

נקודת עצירה: גל ועומר עוברים על המילון ומתקנים, לפני שהוא נשמר.

### Task 3: לפחות 50 מודעות מיד 2, בלי פרטים אישיים ובלי מספרי רישוי

- Acceptance criteria: (6, 7, 8, 11)
  - לפחות 5 מודעות לכל אחד מ-10 הדגמים הנפוצים, ולפחות 3 שנים שונות לכל דגם. בלי כפילויות.
    כל מודעה שייכת לרשומה במאגר. לפחות 5 מראות נזק בחוץ של הרכב.
  - אין שם או טלפון של מוכר. טלפון בטקסט נמחק בחילוץ ושוב בטעינה.
  - בכל התמונות מספר הרישוי מטושטש: קודם במודל, ואחר כך במעבר ידני של גל ועומר.
- Test that proves it: בדיקת יחידה למחיקת טלפונים, בכמה צורות כתיבה.
  בדיקה שטוענת את `data/real/` ובודקת את המספרים, השנים והקשר לדגמים.
  הנזק, השמות והלוחיות נבדקים ידנית, והתוצאה נרשמת ב-Test evidence.
- Files: `src/data_loading/loader.py`, `src/data_loading/prepare_listings.py`,
  `data/real/collected_listings.json`, `data/real/listings.json`, `data/real/images/`,
  `tests/data_loading/`
- Depends on: 1

נקודות עצירה: לפני כל הורדה של תמונות אני אומר כמה קבצים ומאיפה, ומחכה לאישור.
אחרי ההורדה, גל ועומר עוברים על התמונות ומסמנים מודעות עם נזק.
אחרי הטשטוש, גל ועומר עוברים על כל התמונות.

### Task 4: האפליקציה עובדת על הנתונים האמיתיים

- Acceptance criteria: (9, 11)
  - האפליקציה טוענת את `data/real/`, ומסעות 1 עד 5 עובדים עד הסוף.
  - חיפוש הדגמים מחזיר את 3 הדגמים הראשונים שיש להם מודעות. שום רכיב לא תלוי במזהים של נתוני הדוגמה.
  - בכל מסך כתוב שהנתונים אמיתיים, אבל החיפוש וההמלצה עוד לא.
  - כל הבדיקות עוברות בלי אינטרנט ובלי מפתחות.
- Test that proves it: בדיקת יחידה לחיפוש הדגמים. בדיקות המסכים ובדיקת המסע השלם ממשיכות לעבור.
  ובדיקת מסע שלם נוספת, על `data/real/`.
- Files: `src/ui/startup.py`, `src/ui/app.py`, `src/model_search/search.py`,
  `tests/model_search/`, `tests/integration/`, `tests/ui/`
- Depends on: 2, 3

### Task 5: מסמכים, בנייה מחדש, והקישור הציבורי

- Acceptance criteria: (10, 12)
  - `README.md` מסביר מאיפה הנתונים, ואיך בונים מחדש את מאגר הדגמים ואת המילון.
  - `docs/architecture.md` מעודכן: מקור המודעות, אחוז ירידת הערך, והתיקייה `data/real/`.
  - הורדה חדשה של הריפו לתיקייה ריקה בונה מחדש את המאגר ואת המילון לפי `README.md` בלבד.
  - לפני המיזוג: מסעות 1 עד 5 עוברים עד הסוף במחשב, על הנתונים האמיתיים.
  - מיד אחרי המיזוג: אדם שפותח את הקישור הציבורי עובר את מסעות 1 עד 5 על הנתונים האמיתיים.
- Test that proves it: הרצה של ההוראות בתיקייה חדשה, ומעבר ידני במחשב. שתי התוצאות נרשמות ב-Test evidence.
  את המעבר על הקישור הציבורי רושמים בבקשת המיזוג, אחרי המיזוג.
- Files: `README.md`, `docs/architecture.md`
- Depends on: 4

הקישור הציבורי רץ מ-`main`, ולכן נבדק רק אחרי המיזוג. גל ועומר החליטו לא לפתוח אפליקציה זמנית מהענף.
אם משהו נשבר בקישור, מתקנים בענף חדש.

## Risks

- לא ברור עדיין מאיזה מאגר ב-`data.gov.il` לוקחים את מספר הרכבים על הכביש, ואיך מחברים אותו למאגר הדגמים
  ולמחירון. בודקים את זה בתחילת משימה 1. אם אין מפתח משותף, נעצור ונציע דרך אחרת.
- יד 2 יכולים להציג בדיקת רובוט. לכן מנסים מודעה אחת מיד אחרי משימה 1.
  אם הם חוסמים, לפי האפיון גל ועומר מעתיקים ביד.
- ייתכן שאין מספיק מודעות עם נזק בין 10 הדגמים. האפיון כבר מתיר מודעה עם נזק של דגם אחר מהמאגר.
- מודל הלוחיות יכול לפספס לוחית. לכן יש מעבר ידני על כל התמונות.
- `Claude` יכול להמציא כתיבים, או לתת לשני דגמים אותו כתיב. המעבר הידני והבדיקה של הכפילויות תופסים את זה.
- השרת של האירוח רץ על לינוקס, ויש לו פחות זיכרון. משהו שעובד במחשב יכול להישבר שם,
  למשל שם של קובץ תמונה עם אותיות גדולות. נגלה את זה במעבר על הקישור, מיד אחרי המיזוג.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16
- [x] /sdlc:plan: 5 tasks
- [x] /sdlc:build: task 1
- [ ] /sdlc:test
- [ ] /sdlc:review
- [ ] /sdlc:code-simplify

## Test evidence

- 2026-12-17 16:42 · task 1 RED · `pytest tests/data_loading/test_build_models.py -q` → collection error, `No module named 'src.data_loading.build_models'` (expected)
- 2026-12-17 16:43 · task 1 GREEN · `pytest tests/data_loading/test_build_models.py -q` → 18 passed
- 2026-12-17 16:44 · task 1 RED · `pytest tests/data_loading/test_real_data.py -q` → 2 failed, `data/real/models.json` missing (expected)
- 2026-12-17 16:44 · task 1 · `python -m src.data_loading.build_models` → 293 records of 30 models saved to `data/real/models.json`
- 2026-12-17 16:46 · task 1 GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 106 passed, lint clean
- 2026-12-17 17:32 · task 3 RED · `pytest tests/data_loading/test_prepare_listings.py -q` → collection error, `remove_phones` and `prepare_listings` missing (expected)
- 2026-12-17 17:33 · task 3 · `python -m src.data_loading.prepare_listings yad2_cars_10_models.json yad2_cars.json` → 35 listings saved, report of what is missing
- 2026-12-17 17:33 · task 3 GREEN (partial) · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 123 passed, lint clean
- 2026-12-17 18:02 · task 3 RED · `pytest tests/data_loading/test_prepare_listings.py -q` → 2 failed: more than 5 per model dropped, monthly price kept (expected)
- 2026-12-17 18:03 · task 3 RED · `pytest tests/data_loading/test_download_images.py -q` → collection error, `download_images` missing (expected)
- 2026-12-17 18:04 · task 3 · `python -m src.data_loading.prepare_listings` on the three collected files → 69 listings, 403 images
- 2026-12-17 18:04 · task 3 GREEN (partial) · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 126 passed, lint clean
- 2026-12-17 18:16 · task 3 · `python -m src.data_loading.prepare_listings` on the 35 earlier listings and the 27 new → 61 listings, 380 images (Gal and Omer chose these 61)
- 2026-12-17 18:24 · task 3 · `python -m src.data_loading.download_images` → 380 images, 64 MB, all JPEG, in `data/unblurred_images/` (ignored by git)
- 2026-12-17 · task 3 · manual: Gal and Omer deleted 5 unrelated images and tagged damage in red. 76 listings, 448 images, 17 listings with visible damage; list and folder match
- 2026-12-17 · task 3 GREEN (partial) · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 126 passed, lint clean
- 2026-12-17 19:22 · task 3 RED · `pytest tests/data_loading/test_blur_plates.py -q` → collection error, `blur_plates` missing (expected)
- 2026-12-17 19:23 · task 3 RED · `pytest tests/data_loading/test_blur_plates.py -q` → `tiles` missing (expected)
- 2026-12-17 19:24 · task 3 · `python -m src.data_loading.blur_plates` → 448 images blurred to `data/real/images/`, 50 MB, no plate found in 158
- 2026-12-17 19:24 · task 3 GREEN (partial) · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 132 passed, lint clean
- 2026-12-17 · task 3 · manual (criterion 7): read all 76 texts. Two private first names replaced with `[הוסר]` (`yad2-q8nfm3yq`, `yad2-sl20dyq9`). Business and street names kept
