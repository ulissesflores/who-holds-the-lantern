<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# תרומה למאגר

[English](../../CONTRIBUTING.md) · [Português (Brasil)](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md) · [Italiano](CONTRIBUTING.it.md) · **עברית**

המאגר הזה מלווה הערכה שהסתיימה. הרישומים המוקדמים שלה, הפלטים, הקוד שהורץ וחותמות הזמן קפואים: ה־hash שלהם נרשם
וקיבל חותמת זמן, ולכן קבצים אלה אינם נערכים, אינם מועברים ואינם מעוצבים מחדש. בפועל:

- **טעויות בקובץ קפוא** אינן מתוקנות במקום. הן נרשמות, עם תאריך, ב־`data/ERRATA.md`, יחד עם ההשלכה שלהן.
  אם מצאתם טעות, פתחו issue שמצטטת את הקובץ, את השורה ואת מה שאינו נכון.
- **ניתוחים חדשים** אינם משנים הכרעה שנרשמה. הם נכתבים במסמך נפרד ומתוארך, ואם הם צריכים קוד, בקבצים חדשים המסומנים כ־post hoc,
  כמו `scripts/table7_contrasts.py` ו־`code/lantern/kit.py`.
- **תיקונים והרחבות של הכלים** (`run_all.py`, `make_provenance.py`, `verify_trail.py`, בדיקות, CI, תיעוד) מתקבלים בברכה
  כ־pull requests.

הענף `main` מקבל שינויים רק דרך pull request: בדיקות ה־CI‏ `verify (3.11)`, ‏`verify (3.12)` ו־`lint` חייבות לעבור בענף
מעודכן ביחס ל־`main`, ההתחייבויות חתומות והמיזוג הוא squash (ADR 0015). ה־CI מתקין את החבילות לפי hash מתוך
`.github/requirements/`; pull request ששינה תלות מייצר מחדש את הקבצים האלה בפקודה שבכותרת שלהם.

לפני פתיחת pull request, משורש המאגר:

```bash
uv run --project . --python 3.12 --extra dev python run_all.py     # חייב להסתיים ב־"provenance verified"
uvx ruff check . && uvx ruff format --check .
uvx interrogate -f 100 code scripts tests run_all.py make_provenance.py verify_trail.py
uvx --from "reuse[charset-normalizer]" reuse lint
```

כל שינוי ב־`code/`, ב־`scripts/`, ב־`tests/`, ב־`data/`, ב־`colab/`, ב־`timestamps/`, ב־`bundles/` או ב־`output/` משנה את
ה־`chain_hash`; מי שמתחזק את המאגר מחשב אותו מחדש בפקודה `python make_provenance.py` בגרסה שמקבלת את השינוי. קובצי Python חדשים נושאים
כותרת SPDX ו־docstring של מודול בסגנון numpy, וכל פונקציה נושאת docstring בסגנון numpy.

**מדיניות בדיקות.** פונקציונליות חדשה בעלת משקל מגיעה עם בדיקות באותו pull request: מודול, סקריפט או מספר מפורסם חדש
מקבלים קובץ `tests/test_*.py` (או מקרים חדשים בקיים) שהחבילה האוטומטית מריצה, וה־CI חוסם את המיזוג אם היא נכשלת. בדיקות של מספר
מפורסם מאמתות את הערך הרשום ב־`data/paper_numbers.json`.

דוחות שחזור שווים כמו תיקונים: אם `run_all.py` נכשל במחשב שלכם, כתבו באיזו פלטפורמה ובאילו גרסאות של Python ושל הספריות
השתמשתם, והדביקו את השורה שנכשלה.

ההשתתפות כפופה ל[קוד ההתנהגות](CODE_OF_CONDUCT.he.md).
