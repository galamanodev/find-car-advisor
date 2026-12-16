# find-car-advisor

מערכת שמלווה קונה של רכב פרטי יד 2 בישראל, מהתקציב ועד ההחלטה,
ונותנת בסוף המלצה מוסברת אם כדאי לקנות רכב מסוים.
הפירוט המלא: `docs/product.md`.

הפרויקט נבנה על ידי גל ועומר, במסגרת שלושה קורסים: `docs/courses.md`.

## איך מריצים

### באינטרנט
https://find-car-advisor.streamlit.app/

אחרי 12 שעות בלי ביקורים האפליקציה נרדמת. כל מי שפותח את הקישור יכול להעיר אותה,
בלחיצה על הכפתור `Yes, get this app back up!`.

כרגע יש בה רק השלד הדק: הנתונים מומצאים, והתשובות קבועות.

### במחשב
צריך להתקין קודם את `git`, מהאתר `git-scm.com`, ואת פייתון 3.13, מהאתר `python.org`.

בווינדוס צריך גם להגיד לפייתון לקרוא קבצים ב-`UTF-8`, אחרת ההתקנה נכשלת על ההערות העבריות בקובצי הספריות.
עושים את זה פעם אחת בכל מחשב, ואחר כך פותחים טרמינל חדש:
```
setx PYTHONUTF8 1
```

1. מורידים את הריפו, ונכנסים לתיקייה שלו:
   ```
   git clone https://github.com/galamanodev/find-car-advisor.git
   cd find-car-advisor
   ```
2. יוצרים סביבה נפרדת לספריות של הפרויקט, ומתקינים אותן:
   ```
   py -3.13 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements-dev.txt
   ```
3. מריצים את האפליקציה:
   ```
   .venv\Scripts\python -m streamlit run streamlit_app.py
   ```
   היא נפתחת בדפדפן, בכתובת `http://localhost:8501`.
   בפעם הראשונה `Streamlit` עשוי לבקש כתובת מייל. לא חובה, אפשר ללחוץ `Enter`.
   כדי לעצור את האפליקציה, לוחצים `Ctrl+C`.
4. מריצים את הבדיקות:
   ```
   .venv\Scripts\python -m pytest
   .venv\Scripts\python -m ruff check .
   ```

במק ובלינוקס, במקום `py -3.13` כותבים `python3.13`, ובמקום `.venv\Scripts\python` כותבים `.venv/bin/python`.

האפליקציה והבדיקות עובדות בלי מפתחות סודיים, ולכן עוד אין צורך בקובץ `.env`.

### כשהקישור מציג גרסה ישנה
אחרי ששולחים קוד חדש לגיטהאב, השרת לפעמים ממשיך להריץ את הקוד הישן.
מי שפתח את האפליקציה באירוח נכנס ל-`share.streamlit.io`,
לוחץ על שלוש הנקודות ליד האפליקציה, ובוחר `Reboot`.

### פתיחה מחדש של האירוח
צריך את זה רק אם האפליקציה נמחקה, או כדי להחליף גרסת פייתון.
רק מי שהוא מנהל של הריפו בגיטהאב יכול לעשות את זה.

1. נכנסים ל-`share.streamlit.io`, לוחצים על `Create app` ובוחרים לפרוס מהריפו.
2. ממלאים:
   ```
   Repository:      galamanodev/find-car-advisor
   Branch:          main
   Main file path:  streamlit_app.py
   App URL:         find-car-advisor
   ```
3. ב-`Advanced settings` בוחרים פייתון 3.13, ולוחצים על `Deploy`.

## מבנה הפרויקט

| קובץ | מה יש בו |
|---|---|
| `README.md` | מה הפרויקט, איך מריצים אותו, ומבנה הקבצים |
| `CLAUDE.md` | איך עוזר הקוד עובד. מפנה לחוקה |
| `ROADMAP.md` | הפיצ'רים, הסדר והסטטוס |
| `BACKLOG.md` | רעיונות ובאגים שעוד לא נכנסו לתוכנית |
| `streamlit_app.py` | מפעיל את האפליקציה |
| `src/` | הקוד של המערכת. איזו תיקייה שייכת לכל רכיב: `docs/architecture.md` |
| `tests/` | הבדיקות. איך הן מסודרות: `docs/architecture.md` |
| `data/sample/` | נתוני הדוגמה של השלד הדק. מומצאים |
| `requirements.txt` | הספריות שהאפליקציה צריכה |
| `requirements-dev.txt` | כל הספריות לפיתוח: של האפליקציה ושל הבדיקות |
| `pyproject.toml` | הגדרות של `pytest` ושל `ruff` |
| `sdlc/` | המסמכים של כל פיצ'ר: אפיון, תוכנית, משימות וסקירה |
| `.gitignore` | קבצים ש-git מתעלם מהם |
| `.env` | סודות. לא נכנס ל-git לעולם |
| `.env.example` | שמות המשתנים בלבד, בלי ערכים. נכנס ל-git |
| `.github/workflows/tests.yml` | הבדיקות האוטומטיות שגיטהאב מריץ על כל בקשת מיזוג |
| `.github/CODEOWNERS` | ממי גיטהאב מבקש סקירה אוטומטית בכל בקשת מיזוג |
| `docs/product.md` | מה המוצר עושה ולמי, מה מחוץ לתחום, ומתי הגרסה גמורה |
| `docs/constitution.md` | העקרונות שלא שוברים לעולם |
| `docs/architecture.md` | איך המערכת בנויה: הרכיבים, הטכנולוגיות, איפה שומרים מה, ואיך בודקים |
| `docs/courses.md` | הדרישות של שלושת הקורסים |
| `docs/decisions/` | קובץ לכל החלטה. איך ומתי כותבים: `docs/decisions/README.md` |
| `experiments/midterm-llm/` | הניסוי של קורס LLM: הנתונים, המחברות והתוצאות. איך מריצים אותו: `experiments/midterm-llm/README.md` |
| `.claude/kit/` | העותק שלנו של הערכה של הראל. לא מתעדכן מהמקור. השינויים שלנו בו נמצאים בהיסטוריה של גיט |
| `.claude/settings.json` | הגדרות של `Claude Code` לפרויקט: טוען את הערכה מ-`.claude/kit/` |