# Plan: מסווג הנזק

Spec: [spec.md](spec.md)

## Approach

### איפה השינוי
| חלק | איפה | מה יש בו |
|---|---|---|
| אימון | `experiments/damage-classifier/` | מחברת `Colab`, קוד עזר להכנת המאגר ולמדדים, גרפים, טבלאות ו-`README.md` של הקורס |
| המסווג | `src/image_analysis/classifier.py` | טעינת המודל מ-`Hugging Face Hub`, סיווג של תמונה אחת, ומפת חום |
| ניתוח התמונות | `src/image_analysis/analysis.py` | עובר על התמונות של מודעה: קורא, מסווג, ומחשב את מצב הרכב לפי התמונה הכי פגועה |
| ישויות | `src/entities.py` | שדות חדשים: מפת חום ב-`ImageResult`, ומספר התמונות שלא נותחו ב-`ImageAnalysis` |
| עליית האפליקציה | `src/ui/startup.py` | טוען את המסווג פעם אחת. אם הטעינה נכשלה, שומר שאין מסווג, ולא קורס |
| מסך ההמלצה | `src/ui/recommendation.py` | תווית ליד כל תמונה, מפת חום ליד תמונה פגועה, ואזהרות |
| נתוני דוגמה | `data/sample/` | תמונות `JPG` מחלק הבדיקה של המאגר במקום ה-`SVG` |

### איך זה עובד
- **מסווג שאפשר להחליף.** ניתוח התמונות מקבל את המסווג מבחוץ, ולא טוען אותו בעצמו.
  באפליקציה זה המודל האמיתי. בבדיקות זה תחליף קטן שמחזיר תשובה קבועה, בלי `torch` ובלי אינטרנט.
- **הסף שמור עם המודל.** המחברת שומרת ב-`Hugging Face Hub` את המשקלות, את שם הרשת ואת הסף, בקובץ הגדרות אחד.
  כך הסף שנבחר באימון הוא אותו סף שהאפליקציה משתמשת בו.
- **מפת החום כתובה אצלנו**, בעזרת `hooks` של `torch`, בלי ספרייה נוספת. זה בערך 30 שורות, ומונע עוד התקנה.
  מפת החום נשמרת כתמונה בתיקייה `build/heatmaps/`, שלא נכנסת ל-`git`, ו-`ImageResult` מחזיק את הנתיב אליה.
- **כשאין מסווג או שאף תמונה לא נותחה**, `ImageAnalysis` אומר את זה, והמסך מציג את האזהרה הבולטת.
  הציון עדיין מחושב, כי הציון שייך לפיצ'ר 9.
- **הספריות:** `torch` ו-`torchvision` בגרסת `CPU`, ו-`huggingface_hub`. נכנסות ל-`requirements.txt`, כי שירות האירוח מתקין משם.
- **המפתח של `Hugging Face`:** בשם `HF_TOKEN`, ב-`.env` במחשב, ובסודות של שירות האירוח. השם נכנס גם ל-`.env.example`.

### הסדר
האימון בא ראשון, כי בלי מודל אין מה לחבר.
אחר כך המסווג והמסך, ובסוף האירוח והמסמכים.
הסיכון הכי גדול הוא הזיכרון בשירות האירוח, ולכן בודקים אותו כבר בתחילת משימה 2, לפני שבונים את המסך.

## Tasks

### Task 1: אימון המודל ושמירה שלו ב-`Hugging Face Hub`

- Acceptance criteria: (1, 2, 3, 4)
  - המחברת מורידה את המאגר, מוחקת תמונות כפולות לפי `hash`, מאחדת לשתי תוויות,
    ומחלקת ל-70/15/15 לפי שש התוויות המקוריות, עם `seed` קבוע.
  - שתי רשתות מאומנות, `MobileNetV3` ו-`EfficientNet-B0`. הסף נבחר על חלק האימות, כך שה-`recall` לפחות 90%.
  - חלק הבדיקה נבדק פעם אחת, בסוף. ה-`recall` שלו לפחות 90% ברשת שנבחרה.
  - טבלת התוצאות כוללת את שתי הרשתות ואת התוצאות של המאמר. יש גרפים של האימון, טבלת טעויות,
    ודוגמאות של סיווגים נכונים ושגויים עם מפות חום.
  - המודל, שם הרשת והסף נשמרים במאגר פרטי ב-`Hugging Face Hub`.
  - אופציונלי: המודל נבדק גם על המאגר של `Kaggle`.
- Test that proves it: הרצה מלאה של המחברת ב-`Colab`, והמספרים בטבלת התוצאות.
  קוד העזר (חלוקה, מחיקת כפולים, מדדים) נבדק בבדיקות יחידה קטנות, בתוך `experiments/damage-classifier/`.
- Files: `experiments/damage-classifier/` (מחברת, `damage_lib.py`, בדיקות, `README.md`, גרפים ותוצאות)
- Depends on: כלום

נקודות עצירה:
- **התקנות:** לפני שמתקינים ספריות במחשב, אני מסביר מה ולמה, ומחכה לאישור שלך.
- **חשבון `Hugging Face`:** צריך חשבון, מאגר פרטי למודל ומפתח. אתה פותח אותם, ושם את המפתח ב-`.env` וב-`Colab`. אני לא נוגע במפתח.
- **הרצה ב-`Colab`:** אתה מריץ את המחברת שם, כי שם יש מעבד גרפי. אני כותב אותה ומסביר כל שלב.

### Task 2: המסווג בתוך רכיב ניתוח התמונות

- Acceptance criteria: (5, 6, 11, ומקרי הקצה של תמונה שאי אפשר לקרוא ומודעה בלי תמונות)
  - בדיקת זיכרון ראשונה: המודל נטען במחשב, וכמות הזיכרון שהאפליקציה תופסת נמדדת ונרשמת.
  - תמונה שאפשר לקרוא מקבלת תווית, פגוע או תקין, והסתברות, לפי הסף מקובץ ההגדרות.
  - לתמונה פגועה יש מפת חום. לתמונה תקינה אין.
  - תמונה פגומה או `SVG` מסומנת כלא רלוונטית, בלי תווית, ושאר התמונות מסווגות.
  - בלי מסווג, אף תמונה לא מסווגת, ו-`ImageAnalysis` אומר שהניתוח נכשל.
  - מצב הרכב נקבע לפי התמונה הכי פגועה מעל הסף.
- Test that proves it: בדיקות יחידה ב-`tests/image_analysis/` עם מסווג מדומה, ובדיקה אחת של מפת החום על רשת זעירה שנבנית בתוך הבדיקה, בלי הורדה.
- Files: `src/image_analysis/classifier.py`, `src/image_analysis/analysis.py`, `src/entities.py`,
  `tests/image_analysis/test_analysis.py`, `tests/image_analysis/test_classifier.py`
- Depends on: 1

### Task 3: המסך, האזהרות ונתוני הדוגמה

- Acceptance criteria: (5, 6, 7, 8, 11)
  - האפליקציה טוענת את המסווג פעם אחת כשהיא עולה. אם הטעינה נכשלה, היא ממשיכה לעבוד.
  - במסך ההמלצה: התווית ליד כל תמונה, ומפת החום ליד כל תמונה פגועה.
  - כשאף תמונה לא נותחה: אזהרה בולטת ליד הציון, שההמלצה לא מבוססת על התמונות ולכן לא מדויקת.
  - כשחלק מהתמונות לא נותחו: כתוב כמה, מתוך כמה.
  - נתוני הדוגמה משתמשים בתמונות `JPG` מחלק הבדיקה של המאגר, ובהן גם תמונות פגועות.
  - כל בדיקות המסך הקיימות עוברות, עם המסווג המדומה.
- Test that proves it: בדיקות מסך ב-`tests/ui/test_listing_to_recommendation.py` לכל אחד מהמצבים,
  ו-`tests/integration/test_full_journey.py`. אחר כך בדיקה ידנית בדפדפן, במחשב ובגודל של טלפון.
- Files: `src/ui/startup.py`, `src/ui/recommendation.py`, `data/sample/`,
  `tests/ui/test_listing_to_recommendation.py`, `tests/integration/test_full_journey.py`
- Depends on: 2

### Task 4: אירוח, מדידות ומסמכים

- Acceptance criteria: (4, 9, 10, 12)
  - האפליקציה עולה בקישור הציבורי עם המודל, בלי לחרוג מהזיכרון.
  - ניתוח של מודעה מנתוני הדוגמה מהיר בקישור, נבדק בעין. המדידה של 10 תמונות היא מהמחשב (משימה 2).
  - גל עובר על 10 תמונות מחלק הבדיקה ומאשר את מפות החום.
  - `README.md` מסביר איך מאמנים מחדש ואיך שמים את המפתח. `.env.example` כולל את `HF_TOKEN`.
  - `docs/architecture.md` מעודכן: הרשת, הסף, מפת החום והשדות החדשים. `docs/courses.md` מפנה לתוצרים.
- Test that proves it: מדידה ובדיקה ידנית בקישור הציבורי, ובדיקה ידנית של גל. `pytest -q` ו-`ruff check .` אחרי עדכון המסמכים.
- Files: `requirements.txt`, `README.md`, `.env.example`, `docs/architecture.md`, `docs/courses.md`
- Depends on: 3

נקודת עצירה: גל שם את `HF_TOKEN` בסודות של שירות האירוח.

## Risks

- **הזיכרון בשירות האירוח (2.7GB).** `torch` כבד. נדע בתחילת משימה 2, כשנמדוד במחשב, ובמשימה 4 בקישור הציבורי.
  אם חורגים, עוצרים ומחליטים יחד: רשת קטנה יותר, או שירות אחר.
- **הבדיקות בגיטהאב יהיו איטיות יותר**, כי צריך להתקין את `torch`. גרסת ה-`CPU` קטנה יותר, וה-`cache` של `pip` בגיטהאב עוזר.
- **בדיקה בקישור הציבורי לפני המיזוג.** האירוח מחובר ל-`main`. כדי לבדוק את הענף, פותחים בשירות האירוח אפליקציה זמנית מהענף, וסוגרים אותה בסוף.
- **המודל לא מגיע ל-90%.** משנים קודם את הסף ואת האימון. אם זה לא מספיק, עוצרים ומחליטים יחד, ולא משנים את היעד בשקט.
- **המאגר צולם רק מפינה של הרכב.** יכול להיות שהמודל יהיה פחות טוב על תמונות מהצד. כותבים את זה כמגבלה בתוצאות, ובודקים על 5 המודעות של עומר אם הן כבר ב-`main`.
- **`hash` מוצא רק עותקים זהים.** תמונה כמעט זהה, למשל אחרי שינוי גודל, לא תימצא. כותבים את זה כמגבלה.
- **הבדיקות בתיקייה `experiments/`** לא רצות היום, כי `pytest` מחפש רק ב-`tests/`. מריצים אותן במפורש, ורושמים את ההרצה בראיות.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-18 after 6 questions
- [x] /sdlc:plan: 4 tasks
- [x] /sdlc:build: tasks 1-4 done
- [x] /sdlc:test: 12 criteria and 13 decisions mapped, 7 gaps closed, 1 bug fixed (quoted token in .env)
- [x] /sdlc:review: 9 findings: 6 fixed, 3 won't fix for now
- [x] /sdlc:code-simplify: nothing to simplify

## Test evidence

- 2026-12-18 17:20 · לפני הבנייה, אחרי התקנת `.venv` · `pytest -q` ואז `ruff check .` → 86 passed, lint clean
- 2026-12-18 17:30 · task 1 RED · `pytest experiments/damage-classifier/tests -q` → 1 error (expected: אין עדיין `damage_lib.py`)
- 2026-12-18 17:32 · task 1 GREEN · `pytest experiments/damage-classifier/tests -q` → 18 passed
- 2026-12-18 17:40 · task 1 · כל תאי הקוד ב-`train.ipynb` עוברים `ast.parse` → המחברת תקינה תחבירית. עוד לא רצה ב-`Colab`
- 2026-12-18 17:46 · task 1 · `pytest -q` ואז `ruff check .` → 86 passed, lint clean
- 2026-12-18 18:15 · task 1 · גל הריץ את `train.ipynb` ב-`Colab` (`T4 GPU`) → 0 שגיאות. 15 כפולות נמחקו, חלוקה 1,599/343/343
- 2026-12-18 18:15 · task 1 · בחירה על חלק האימות → שתי הרשתות עם `recall` 90.2%. נבחרה `mobilenet_v3_large`, הסף 0.236. גל החליט להשאיר את הכלל של "המהירה"
- 2026-12-18 18:15 · task 1 · חלק הבדיקה, פעם אחת → `recall` 92.0%, `precision` 92.4%, `accuracy` 89.8% (206/18/17/102). עומד ביעד
- 2026-12-18 18:15 · task 1 · המודל, שם הרשת והסף נשמרו ב-`galamano/find-car-advisor-damage`, מאגר פרטי
- 2026-12-18 18:28 · task 1 · `pytest -q`, `pytest experiments/damage-classifier/tests -q` ואז `ruff check .` → 86 passed, 18 passed, lint clean
- task 1 · אופציונלי, לא נעשה: מבחן על המאגר של `Kaggle`
- 2026-12-18 18:40 · task 2 · התקנה ב-`.venv`: `torch 2.16.0+cpu`, `torchvision 0.29.2+cpu`, `huggingface_hub 2.8.0`
- 2026-12-18 18:45 · task 2 · מדידת זיכרון במחשב: `streamlit` ו-`torch` אחרי `import` → 305MB. אחרי הורדה וטעינה של המודל האמיתי (16MB) → 345MB. אחרי סיווג של 10 תמונות → 355MB, שיא 358MB. 10 תמונות ב-168ms
- 2026-12-18 18:50 · task 2 RED · `pytest -q tests/image_analysis` → 2 errors (expected: אין עדיין `classifier.py`)
- 2026-12-18 18:55 · task 2 GREEN · `pytest -q tests/image_analysis` → 19 passed
- 2026-12-18 19:02 · task 2 · `pytest -q`, `ruff check .` ו-`ruff format --check src tests` → 102 passed, lint clean, format clean
- task 2 · שינוי מהתוכנית: החיבור של המסווג לאפליקציה (`load_app_classifier` ב-`src/ui/startup.py`) נעשה כבר כאן ולא במשימה 3, כי בלי זה `listings.py` לא היה עובד עם החתימה החדשה. בבדיקות המסכים הוא מוחלף בתחליף ב-`tests/conftest.py`
- 2026-12-18 19:06 · task 2 · `torch`, `torchvision` ו-`huggingface_hub` נוספו ל-`requirements.txt` כבר עכשיו (בתוכנית: משימה 4), כי הבדיקות של המסווג צריכות אותן בגיטהאב. `pip install --dry-run -r requirements-dev.txt` → נפתר בלי שגיאות
- 2026-12-18 19:20 · task 3 RED · `pytest -q tests/ui` → 1 error (expected: אין עדיין `ANALYSIS_FAILED` ו-`HEATMAP_CAPTION` ב-`recommendation.py`)
- 2026-12-18 19:25 · task 3 GREEN · `pytest -q` → 110 passed. `ruff check .` ו-`ruff format --check .` → clean
- 2026-12-18 19:15 · task 3 · הורדה של 6 תמונות מחלק הבדיקה של `DrBimmer/comprehensive-car-damage` והרצה של המודל האמיתי עליהן: FB_313 → 1.0, FC_331 → 0.93, RC_106 → 0.59 (פגועות, נכון). RN_287 → 0.008 (תקינה, נכון). FN_49 → 0.97 ו-RN_52 → 0.50 (תקינות שסומנו פגועות: התראות שווא)
- 2026-12-18 20:05 · task 3 · הורדה של עוד 4 תמונות תקינות. המודל: FN_34 → 0.005, RN_228 → 0.001, RN_265 → 0.012 (תקינות, נכון). RN_150 → 0.223 לא נכנסה, כי היא ממש על הסף. נתוני הדוגמה: 8 תמונות `JPG`, והמקור של כל אחת ב-`data/sample/images/SOURCES.md`. ה-`SVG` נמחקו
- 2026-12-18 20:10 · task 3 · `pytest -q` → 110 passed. `ruff check .` ו-`ruff format --check .` → clean
- 2026-12-18 20:20 · task 3 · בדיקה ידנית בדפדפן עם המודל האמיתי. `picanto-2`: "2 מתוך 3 תמונות סומנו כפגועות", ומפת חום מתחת לכל תמונה פגועה. במחשב ובגודל טלפון (375×812) כל מפת חום מופיעה מתחת לתמונה שלה. עם מפתח שגוי ותיקיית מטמון ריקה: אזהרה אדומה מעל הציון, ואין תמונות
- task 3 · ממצא: `hf_hub_download` משתמש בעותק השמור במחשב גם כשהמפתח שגוי. בשירות האירוח אין עותק כזה, אז שם מפתח שגוי מכשיל את הטעינה. במשימה 4 בודקים את זה בקישור הציבורי
- task 4 · שינוי בספק: קריטריון 9 נמדד במחשב (10 תמונות ב-168ms, משימה 2) ונבדק בעין בקישור, במקום מדידה של 10 תמונות בקישור. החלטה של גל, כי בנתוני הדוגמה אין מודעה עם 10 תמונות
- 2026-12-18 21:05 · task 4 · אפליקציה זמנית מהענף, `find-car-advisor-test.streamlit.app`. בניסיון הראשון היומן הראה `Failed to load secrets` (המפתח נכתב בלי מירכאות), ואחר כך `401` מ-`Hugging Face`. האזהרה האדומה הופיעה במסך כמו שצריך. גל תיקן את הסוד והפעיל מחדש
- 2026-12-18 21:15 · task 4 · בדיקה בקישור, אחרי התיקון. `tucson-1`: "1 מתוך 3 תמונות סומנו כפגועות", עם מפת חום על האחור המעוך. ההמלצה הופיעה תוך בערך 8 שניות, כולל ההורדה הראשונה של המודל. `tucson-2`: "0 מתוך 2", תוך פחות מ-2 שניות. האפליקציה לא קרסה, אז אין חריגה מהזיכרון (במחשב: 358MB בשיא)
- 2026-12-18 21:30 · task 4 · גל עבר על מפות החום ב-`figures/examples_correct_damaged.png` וב-`figures/examples_correct_clean.png` (6 פגועות ו-6 תקינות מחלק הבדיקה). בפגועות, האדום יושב על הנזק ב-5 מתוך 6. בתמונה 3 הוא יושב על הגלגל, והפנס השבור מסומן רק בצהוב. הסיווג שם נכון (0.91). קריטריון 12 עומד ("ברוב התמונות הפגועות"), ותמונה 3 היא חריגה מוכרת
- 2026-12-18 21:32 · task 4 · אחרי עדכון המסמכים: `pytest -q` → 110 passed. `ruff check .` → clean
- 2026-12-18 21:35 · /sdlc:test · סוכן `test-engineer` מיפה 12 קריטריונים ו-13 החלטות. קריטריונים 9, 10 ו-12 מכוסים בראיות ידניות, בכוונה. נמצאו 7 פערים ובאג אחד
- 2026-12-18 21:38 · /sdlc:test RED · `pytest -q tests/ui/test_startup.py` → `test_quoted_token_in_env_file_has_no_quotes` failed (expected: `HF_TOKEN="abc"` ב-`.env` נקרא עם המירכאות, ולכן `Hugging Face` מחזיר 401)
- 2026-12-18 21:40 · /sdlc:test GREEN · `_hf_token` מוריד מירכאות. בדיקות חדשות: קריאה מ-`.env`, מפתח עם מירכאות, אין מפתח; `JPG` פגום וחתוך; `PNG` שקוף ובשחור-לבן; `load_classifier` מקבצים מדומים; מפת חום שכבר קיימת לא נוצרת שוב; האזהרה ממש לפני הציון; קובץ החלוקה השמור (בלי חפיפה, 70/15/15 לכל תווית)
- 2026-12-18 21:42 · /sdlc:test · `pytest -q` → 120 passed. `pytest experiments/damage-classifier/tests -q` → 19 passed. `ruff check .` ו-`ruff format --check .` → clean
- /sdlc:test · נשאר להחלטה ב-`/sdlc:review`: `load_app_classifier` שומר כישלון טעינה (`None`) עד הפעלה מחדש. ומפת חום שמורה לא מתעדכנת אם המודל מתחלף, כי השם שלה נקבע רק לפי הנתיב של התמונה
- 2026-12-18 21:55 · review 1 RED · `pytest -q -k two_buyers` → failed: `RuntimeError: cannot register a hook on a tensor that doesn't require gradient` (expected: הסיווג של קונה שני נתקל בוו של מפת החום)
- 2026-12-18 21:57 · review 1 GREEN · מנעול ב-`TorchDamageClassifier`. `pytest -q` → 121 passed, `ruff` clean
- 2026-12-18 22:02 · review 2 RED · `pytest -q tests/ui/test_startup.py` → 7 errors (expected: אין עדיין `cached_classifier`, הפונקציה שנשמרת במטמון רק כשהטעינה מצליחה)
- 2026-12-18 22:04 · review 2 GREEN · `cached_classifier` שמור במטמון וזורק שגיאה, ו-`load_app_classifier` תופס אותה. `test_failed_load_is_tried_again_on_the_next_analysis` עובר. `pytest -q` → 122 passed, `ruff` clean
- 2026-12-18 22:10 · review 3 RED · `pytest -q tests/ui/test_app.py` → 2 failed (expected: המודל לא נטען כשהאפליקציה נפתחת)
- 2026-12-18 22:13 · review 3 GREEN · `show_app` טוען את המודל פעם אחת לכל ביקור, עם `st.spinner`. גם הניתוח מציג `st.spinner`. `pytest -q` → 124 passed, `ruff` clean
- 2026-12-18 22:20 · review 4 RED · `pytest -q tests/image_analysis` → 3 failed (expected: אין `model_id`, מודל חדש מקבל את מפת החום הישנה, וקובץ חלקי נשאר)
- 2026-12-18 22:24 · review 4 GREEN · `model_id` במסווג, בשם של מפת החום, וכתיבה דרך קובץ זמני עם `os.replace`. `pytest -q` → 126 passed, `ruff` clean
- 2026-12-18 22:30 · review 7 RED · `pytest -q tests/image_analysis/test_analysis.py` → 2 failed (expected: אין `skip_reason`, וכשהמסווג לא נטען כל התמונות נספרו כ"לא נקראו")
- 2026-12-18 22:33 · review 7 GREEN · `skip_reason` ב-`ImageResult`, ו-`unreadable_images` נגזר ממנו. `pytest -q` → 126 passed, `ruff` clean
- 2026-12-18 22:40 · review 8 RED · `pytest -q tests/image_analysis/test_analysis.py` → 2 failed (expected: `RuntimeError` בתמונה אחת ושגיאה במפת החום הפילו את כל המודעה)
- 2026-12-18 22:43 · review 8 GREEN · כל שגיאה בתמונה נתפסת ונרשמת ביומן. מפת חום שנכשלה משאירה את התווית. `pytest -q` → 128 passed, `ruff` clean
- 2026-12-18 22:55 · /sdlc:code-simplify · עברנו על 8 הקבצים שהשתנו ב-`src/` וב-`damage_lib.py`. אין פישוט שמשאיר את ההתנהגות זהה ומקל על הקריאה. הערה לפיצ'ר 8: `ImageResult.relevant` שווה תמיד ל-`skip_reason is None`. כדאי לאחד אותם כשהמסנן יוסיף סיבה משלו, אבל זה משנה את הממשק ואת הבדיקות, ולכן זה לא פישוט
- 2026-12-18 22:56 · /sdlc:code-simplify · `pytest -q` → 128 passed. `pytest experiments/damage-classifier/tests -q` → 19 passed. `ruff check .` ו-`ruff format --check .` → clean
- 2026-12-18 23:05 · /sdlc:pr · `pytest -q` → 128 passed. `pytest experiments/damage-classifier/tests -q` → 19 passed. `ruff check .` → All checks passed. `ruff format --check .` → 58 files already formatted
