# Plan: טעינת נתונים

Spec: [spec.md](spec.md)

## Approach

### איפה הקוד
הכול ברכיב טעינת הנתונים, בתיקייה `src/data_loading/`, כי לפי `docs/architecture.md`
הוא זה שקורא את הקבצים הגולמיים, מנקה אותם ומחשב את המחיר המשוער.

| קובץ | מה יש בו | מתי רץ |
|---|---|---|
| `src/data_loading/build_models.py` | מוריד מ-`data.gov.il` ובונה את מאגר הדגמים | פעם אחת, במחשב של מפתח |
| `src/data_loading/loader.py` | טוען תיקיית נתונים ומוחק טלפונים | בכל פעם שהאפליקציה עולה |

התוצרים נשמרים בתיקייה `data/real/`:
- `models.json`: מאגר הדגמים, עם השמות שהקונה מכיר.
- `model_images.json` ותיקייה `model_images/`: תמונה כללית לכל דגם, והקרדיט שלה.
- `listings.json` ותיקייה `images/`: המודעות והתמונות המטושטשות. בכל מודעה יש גם את הקישור המקורי ואת סימון הנזק,
  לבדיקה של מסווג הנזק בפיצ'ר 7. האפליקציה מתעלמת מהשדות האלה.

### איך זה עובד
- החישובים בסקריפטים, כמו המחיר, בחירת הגרסה הנפוצה והתרגום לערכים של `schema.json`,
  הם פונקציות קטנות שנבדקות על נתונים קטנים שכתבנו בבדיקה. ההורדה עצמה לא נבדקת אוטומטית,
  כי הבדיקות רצות בלי אינטרנט.
- השם שהקונה רואה מגיע מהטבלה `DISPLAY_NAMES` ב-`build_models.py`, ונכנס ישר ל-`models.json`.
  המזהה של הדגם נשאר עם השם של משרד התחבורה. הכתיבים עברו לפיצ'ר 4, כי רק חיפוש הדגמים משתמש בהם.
- מספר הרכבים על הכביש מגיע ממאגר שלישי ב-`data.gov.il`, "כמויות כלי רכב לפי תוצר, דגם ושנת יצור".
  שלושת המאגרים מתחברים לפי קוד יצרן, קוד דגם ושנה.
- במאגר הממשלתי לאותו דגם יש כמה שמות מסחריים, כמו `COROLLA` ו-`COROLLA HSD SDN`.
  גל ועומר החליטו לאחד אותם בטבלה בקוד, `MODEL_NAME_MERGES`, כי קונה חושב על "קורולה 2019".
  החיסרון: הנתונים הטכניים לקוחים מהגרסה הנפוצה ביותר, אז קורולה משנה שרוב הגרסאות שלה היברידיות מסומנת כהיברידית.
- השדה `trim` של דגם מקבל את רמת הגימור של הגרסה הנפוצה ביותר, שממנה נלקחו הנתונים הטכניים.
- אחוז ירידת הערך הוא קבוע אחד בקוד, `0.88`, עם הסבר.
- גל ועומר אוספים את המודעות בעצמם, לקבצים, במקום לשלוח קישורים אחד אחד.
  סקריפט חד פעמי מחק כפילויות, ניקה את שם הדגם, רוקן "כל הארץ", והוריד מודעה עם תשלום חודשי במקום מחיר.
  כל שאר המודעות נשארו, גם יותר מ-5 לדגם. גל ועומר החליטו. האיסוף נגמר, והסקריפט נמחק.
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
  ובודק את מה שאפשר לבדוק בקוד: מספר הדגמים והמודעות, השמות, והקשר בין מודעה לדגם.

### הסדר
מאגר הדגמים ראשון, כי כל השאר תלוי בו: השמות ניתנים לדגמים שלו, והמודעות נאספות לפי 10 הדגמים הנפוצים.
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

### Task 2: השם שהקונה רואה, לכל דגם

- Acceptance criteria: (4, 11)
  - ב-`data/real/models.json` לכל דגם יש השם שהקונה מכיר, כמו "קורולה" במקום `COROLLA`.
  - דגם בלי שם בטבלה עוצר את הסקריפט.
- Test that proves it: בדיקת יחידה לשם ולדגם שחסר בטבלה, ובדיקה ש-`models.json` השמור תואם לטבלה.
- Files: `src/data_loading/build_models.py`, `data/real/models.json`, `tests/data_loading/`
- Depends on: 1

נקודת עצירה: גל ועומר עוברים על 30 השמות.

### Task 3: לפחות 50 מודעות מיד 2, בלי פרטים אישיים ובלי מספרי רישוי

- Acceptance criteria: (6, 7, 8, 11)
  - לפחות 5 מודעות לכל אחד מ-10 הדגמים הנפוצים, ולפחות 3 שנים שונות לכל דגם. בלי כפילויות.
    כל מודעה שייכת לרשומה במאגר. לפחות 5 מראות נזק בחוץ של הרכב.
  - אין שם או טלפון של מוכר. טלפון בטקסט נמחק בחילוץ ושוב בטעינה.
  - בכל התמונות מספר הרישוי מטושטש: קודם במודל, ואחר כך במעבר ידני של גל ועומר.
- Test that proves it: בדיקת יחידה למחיקת טלפונים, בכמה צורות כתיבה.
  בדיקה שטוענת את `data/real/` ובודקת את המספרים, השנים והקשר לדגמים.
  הנזק, השמות והלוחיות נבדקים ידנית, והתוצאה נרשמת ב-Test evidence.
- Files: `src/data_loading/loader.py`, `data/real/listings.json`, `data/real/images/`,
  `tests/data_loading/`
- Depends on: 1

נקודות עצירה: לפני כל הורדה של תמונות אני אומר כמה קבצים ומאיפה, ומחכה לאישור.
אחרי ההורדה, גל ועומר עוברים על התמונות ומסמנים מודעות עם נזק.
אחרי הטשטוש, גל ועומר עוברים על כל התמונות.

### Task 4: האפליקציה עובדת על הנתונים האמיתיים

- Acceptance criteria: (9, 11)
  - האפליקציה טוענת את `data/real/`, ומסעות 1 עד 5 עובדים עד הסוף.
  - חיפוש הדגמים מחזיר את 3 הדגמים הראשונים שיש להם מודעות. כל דגם מופיע פעם אחת,
    בשנה שיש לה הכי הרבה מודעות. אחרת היו מוצגות שלוש קורולות משנים שונות. שום רכיב לא תלוי במזהים של נתוני הדוגמה.
  - בכל מסך כתוב שהנתונים אמיתיים, אבל החיפוש, ניתוח התמונות וההמלצה עוד לא.
  - כל הבדיקות עוברות בלי אינטרנט ובלי מפתחות.
- Test that proves it: בדיקת יחידה לחיפוש הדגמים. בדיקות המסכים ובדיקת המסע השלם ממשיכות לעבור.
  ובדיקת מסע שלם נוספת, על `data/real/`.
- Files: `src/ui/`, `src/model_search/search.py`, `src/prebuild/builder.py`, `src/data_loading/loader.py`,
  `tests/conftest.py`, `tests/model_search/`, `tests/prebuild/`, `tests/integration/`, `tests/ui/`
- Depends on: 2, 3

### Task 6: תמונה לכל דגם

נוספה אחרי משימה 4, לבקשת עומר, ולכן היא לפני משימה 5.

- Acceptance criteria: (13)
  - ברשימת הדגמים מוצגת תמונה לכל דגם, ומתחתיה שם הצלם והרישיון, עם קישורים למקור ולרישיון.
  - לכל 30 הדגמים יש תמונה. דגם בלי תמונה לא שובר את המסך.
- Test that proves it: בדיקת יחידה לטעינה, בדיקה על `data/real/`, והמסע השלם על הנתונים האמיתיים.
- Files: `data/real/model_images.json`, `data/real/model_images/`, `src/entities.py`, `src/data_loading/`,
  `src/ui/models.py`, `tests/`
- Depends on: 2, 4

### Task 5: מסמכים, בנייה מחדש, והקישור הציבורי

- Acceptance criteria: (10, 12)
  - `README.md` מסביר מאיפה הנתונים, ואיך בונים מחדש את מאגר הדגמים.
  - `docs/architecture.md` מעודכן: מקור המודעות, אחוז ירידת הערך, והתיקייה `data/real/`.
  - הורדה חדשה של הריפו לתיקייה ריקה בונה מחדש את מאגר הדגמים לפי `README.md` בלבד.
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
- השרת של האירוח רץ על לינוקס, ויש לו פחות זיכרון. משהו שעובד במחשב יכול להישבר שם,
  למשל שם של קובץ תמונה עם אותיות גדולות. נגלה את זה במעבר על הקישור, מיד אחרי המיזוג.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16
- [x] /sdlc:plan: 5 tasks
- [x] /sdlc:build: all 6 tasks
- [x] /sdlc:test: 12 criteria (5 moved to another feature), 4 gaps closed, 1 skipped as low value
- [x] /sdlc:review: 13 findings: 12 fixed, 1 won't fix
- [x] /sdlc:code-simplify: 3 simplifications, no behavior change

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
- 2026-12-17 · task 3 · manual: Gal and Omer reviewed all 448 blurred images, no fixes needed
- 2026-12-17 19:33 · task 3 RED · `pytest tests/data_loading -q` → 6 failed: `listings.json` missing, phone kept on load (expected)
- 2026-12-17 19:33 · task 3 GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 119 passed, lint clean
- 2026-12-20 13:48 · task 2 RED · `.venv/bin/python -m pytest tests/data_loading -q` → collection error, `DISPLAY_NAMES` missing (expected)
- 2026-12-20 13:48 · task 2 · `python -m src.data_loading.build_models` → same 293 records, only the names changed
- 2026-12-20 13:48 · task 2 GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 121 passed, lint clean
- 2026-12-20 · task 3 · manual: deleted `yad2-xgsd8yjx/06.jpg`, a name and phone were visible on a van. 447 images left
- 2026-12-20 14:00 · task 4 RED · `.venv/bin/python -m pytest -q` → error, `startup.DATA_DIR` missing (expected)
- 2026-12-20 14:02 · task 4 GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 126 passed, lint clean
- 2026-12-20 · task 4 · manual: ran the app locally, preferences to recommendation on a real Corolla listing, all screens fine
- 2026-12-20 14:21 · task 6 RED · `.venv/bin/python -m pytest -q` → 3 failed: models have no image (expected)
- 2026-12-20 14:22 · task 6 GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 128 passed, lint clean
- 2026-12-20 · task 6 · manual: 30 photos from Wikimedia Commons checked by eye, models screen fine on desktop and phone size
- 2026-12-20 14:24 · task 5 · README followed in an empty folder: install, `pytest -q` → 128 passed, `ruff check .` clean, `python -m src.data_loading.build_models` → `models.json` identical to the saved one
- 2026-12-20 · task 5 · manual: app started from the clean folder, journeys 1 to 5 done on real data, no errors. The public link is checked after the merge (criterion 10)
- 2026-12-20 14:32 · /sdlc:test RED · `.venv/bin/python -m pytest -q` → 13 failed: phone formats the loader did not know (expected)
- 2026-12-20 14:32 · /sdlc:test GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 147 passed, lint clean. No real listing text changed
- 2026-12-20 14:32 · /sdlc:test · wrong year in one listing, and a credit without its link, each break the suite (checked, then restored)
- 2026-12-20 · /sdlc:review · manual: 2 key-tag images deleted, phone numbers blurred in 4 images, checked by text recognition and by Omer. 445 images left
- 2026-12-20 · /sdlc:review GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 147 passed, lint clean. Dropping the photo author, dropping the license, or rounding to 1,000 each break the suite (checked in a copy)
- 2026-12-20 · /sdlc:review RED · finding 7 → 3 failed, finding 12 → 1 failed, finding 10 → 1 failed, finding 9 → 5 failed (expected). Findings 6, 8 and 13 are missing tests: each new test fails when the code is broken on purpose
- 2026-12-20 · /sdlc:review GREEN · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 162 passed, lint clean. No real listing text changed by the new phone pattern
- 2026-12-20 · /sdlc:code-simplify · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 162 passed, lint clean, no test edited. Old and new code gave the same results on random cases: 300,076 texts, 20,000 indexes, 4,000 model builds
- 2026-12-20 15:08 · /sdlc:pr gate run · `.venv/bin/python -m pytest -q && .venv/bin/python -m ruff check .` → 162 passed, lint clean. Same tests pass in a clean copy of the branch
- 2026-12-20 15:27 · /sdlc:pr gate run, after merging `main` with feature 7 · `.venv/bin/python -m pytest -q` → 204 passed. `.venv/bin/python -m pytest -q experiments/damage-classifier/tests` → 19 passed. `.venv/bin/python -m ruff check .` → clean
