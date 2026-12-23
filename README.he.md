<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-he-dark.svg">
  <img src="assets/brand/banner-he-light.svg" width="100%" alt="מי מחזיק בפנס? מה שהמשפט האפלטוני של Balestriero ושל LeCun מוכיח, ומה שהצללים אינם מראים. שמונה מחקרים רשומים שואלים במה תלויה ההתכנסות שהמשפט מבטיח: איך נוצרים הזוגות, איזה מקודד קורא את הכיתובים והיכן נקרא הייצוג.">
</picture>

<h3>שמונה מחקרים רשומים שואלים במה תלויה ההתכנסות שהמשפט מבטיח: איך נוצרים הזוגות, איזה מקודד קורא את הכיתובים והיכן נקרא הייצוג.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed%2C_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · **עברית**

</div>

<div dir="rtl">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-he-dark.svg">
  <img src="assets/brand/findings-he-light.svg" width="100%" alt="ארבע תוצאות. מחקר 2b: תחזיות שהוקפאו לפני האימון עומדות בכלל הרשום ב־94 מתוך 96 תאים אינפורמטיביים; החלק שבין אופנויות לבדו מתקיים ב־95. מחקר 7: שלושה מקודדי טקסט קפואים בוחרים תת־מרחבים שונים של אותו זיווג כיתובים, R מ־0.224 עד 0.437 לעומת 0.972 במקרה, k = 32. מחקר 4: קריאת מודל הטוקן הבא ב־[SEP] במקום בצבירה מעלה את R@1 מ־13.9 ל־22.0, לעומת 25.2 ב־JEPA של מבטים טובים, D = 3.13 נקודות, לא חד־משמעי. מחקר 5: 157 מתוך 172 פריטים ברי־חישוב של המאמר שנבחן מתאימים, ארבעה מהם עם קלטים שהוא אינו מדפיס.">
</picture>

המאגר הזה מלווה הערכה של Balestriero ו־LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), הבנויה על התיקון של Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). שמונה מחקרים נרשמו לפני שהורצו (מחקרים 1, 2, 2b, 2c, 3, 4, 5 ו־7; מחקר 6 תוכנן ולא הורץ), עם חותמת זמן של OpenTimestamps ושל RFC 3161, ושובל המחקר מתפרסם כהיטל משורשר בגיבוב, שבו חלק מהרשומות מציגות רק את ערך הגיבוב. ערכת אבחון פוסט־הוק ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) מריצה את אותו מפקד על הנתונים הזוגיים שלך.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="הקלטת מסוף: make_provenance.py --verify מדפיס את ערך הגיבוב של השרשרת של הגרסה החתומה, verify_trail.py מסתיים ב־research trail verified, ו־verify_paper_numbers.py מסתיים ב־169 מתוך 169 מספרים רשומים שמתאימים לקבצים הקפואים.">
</picture>

<p align="center"><sub>הפעלה חוזרת של הבדיקות שאינן דורשות הורדה: החותם, שובל המחקר והמספרים הרשומים (פלט המסוף באנגלית). תסריט ב־<a href="https://github.com/charmbracelet/vhs">vhs</a> ב־<a href="assets/demo/">assets/demo/</a>; הוקלט אחרי החותם הסופי ויוקלט מחדש אחרי כל חותם חדש.</sub></p>

</div>

> [!IMPORTANT]
> **ממצא.** בעולמות סינתטיים, תחזיות שחושבו מאופטימום בצורה סגורה והוקפאו לפני האימון התאימו לאי־ההסכמה בין מקודדים ליניאריים של שתי אופנויות ב־95 מתוך 96 תאים אינפורמטיביים; 94 עומדים בכלל הרשום, שבודק גם שני מקודדים של אותה אופנות (מחקר 2b).
>
> - מחקר 2b נרשם אחרי מחקר 2, שבו תא בקרה נכשל בכל שמונת השילובים.
> - במערך כיתובים אחד, שלושה מקודדי טקסט קפואים בוחרים תת־מרחבים שונים של אותו זיווג (מחקר 7). ההשוואה בין הקריאות אינה חד־משמעית עם שלושה זרעים (מחקר 4).
> - המאגר חוזר על בדיקות מספריות של המשפט (מחקר 1). הוא אינו מוכיח ואינו מפריך אותו.

<div dir="rtl">

המאמר שמציג את המחקרים האלה עדיין לא פורסם. הדף הזה מתאר רק את מה שיש במאגר.

## מה זה תורם

1. תחזית לכמה שני מקודדים ליניאריים של אופנויות שונות אינם מסכימים, שחושבה מאופטימום בצורה סגורה עם רעש הערכה מדומה, הוקפאה לפני האימון ואז נבדקה (95 מתוך 96 תאים אינפורמטיביים; 94 עומדים בכלל המשותף, מחקר 2b), ובדיקה של הסבר באמצעות אופרטור למקודדים גמישים בעולמות סינתטיים (מחקר 2c).
2. מפקד של אופרטור זוגות הכיתובים בשלושה מקודדי טקסט קפואים (מחקר 7) וביקורת קריאה של חיזוי הטוקן הבא מול מודל טקסט בהטמעה משותפת (מחקר 4). הם בוחנים שתי בחירות: המקודד והקריאה.
3. רישום שכל אחד יכול לבדוק: רישומים מוקדמים עם חותמת זמן של OpenTimestamps ושל RFC 3161, היטל ציבורי של שובל המחקר המשורשר בגיבוב, ערך גיבוב אחד של שרשרת SHA-256, בדיקות של כללי ההחלטה ושל 169 הרשומות של `data/paper_numbers.json`, וערכת אבחון פוסט־הוק.

## בקצרה

| | |
| --- | --- |
| מה זה | מאגר מלווה להערכה של arXiv:2610.39302, הבנויה על arXiv:2611.16182; גרסה מועמדת 1.0.0-rc1, [10.5281/zenodo.25534303](https://doi.org/10.5281/zenodo.25534303) |
| מחקרים | שמונה, שנרשמו לפני שהורצו: 1, 2, 2b, 2c, 3, 4, 5 ו־7; מחקר 6 תוכנן ולא הורץ ([`docs/findings.md`](docs/findings.md)) |
| חותמות זמן | 17 הוכחות של OpenTimestamps (ביטקוין) וקבלות של RFC 3161 (FreeTSA) על הרישומים המוקדמים ועל ראשי שובל המחקר ([`timestamps/README.md`](timestamps/README.md)) |
| החלטות | 17 רשומות החלטה ארכיטקטונית ([<code dir="ltr">docs/adr/</code>](docs/adr/README.md)) |
| בדיקות | 668 מקרי בדיקה על כללי ההחלטה ועל 169 הרשומות של `data/paper_numbers.json`; 4 מדולגים בלי `matplotlib` |
| שחזור | מסלול 1: דקות על מעבד, בלי רשת אחרי התקנת התלויות. מסלול 2: שעות, ו־GPU למחקר 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| סביבה | Python 3.11 או 3.12; הסביבה המקומית נעולה ב־[`requirements.lock`](requirements.lock); מחקר 4 רץ בסביבה מתארחת, הרשומה בכל `DONE.json` תחת <code dir="ltr">output/study4/registered/</code> |
| לא מופץ | תמונות וכיתובים של Flickr30k, משקלי המקודדים וקוד המקור (יורדים בגרסאות נעולות, ראו [`NOTICE`](NOTICE)) |

## התחלה מהירה

גוזר מחדש את קובצי ההחלטה מהפלטים הקפואים, מריץ את הבדיקות, בודק את המספרים הרשומים ואת שובל המחקר ומאמת את החותם. שום אימון רשום אינו חוזר, אבל הבדיקות מאמנות מודלים קטנים. ההרצה הראשונה מורידה את התלויות; הבדיקות עצמן אינן משתמשות ברשת:

</div>

<div dir="ltr">

```bash
uv run --project . --python 3.12 --extra dev python run_all.py
```

</div>

<div dir="rtl">

או, בלי `uv`, להתקין את [`requirements.txt`](requirements.txt) ולהריץ `python run_all.py`. הפלט הצפוי, מקוצר (הזמנים משתנים; הפלט באנגלית):

</div>

<div dir="ltr">

```text
== re-derive from frozen outputs (temporary directory)
  ok   Study 2 decision: identical bytes (output/study2/decision.json) [1s]
  ok   Study 2b decision: identical bytes (output/study2b/decision.json) [1s]
  ...
  ok   Study 2c predictions (slow): identical bytes (data/study2c_predictions.json) [210s]
== tests
664 passed, 4 skipped in 71s
== article numbers
hashes: 0 problem(s) in the source files and scripts
  ...
169 of 169 numbers match; 0 do not
== research trail
  ...
research trail verified
== verify seal
seal holds: chain_hash f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
provenance verified
```

</div>

<div dir="rtl">

במערכת הפעלה אחרת או עם ספריית אלגברה לינארית אחרת, חלק מהשורות האלה מציגות <code dir="ltr">bytes differ, ...</code> במקום <code dir="ltr">identical bytes</code>, ושורת מחקר 2c סופרת את הערכים השונים בתאים שהפער הספקטרלי שלהם נמוך מהמינימום של הרצועה, ששום פסק דין אינו קורא; ב־[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) מופיע מה שנמדד ב־Linux ומדוע אף החלטה אינה משתנה (ADR 0014).

האיורים משורטטים מחדש מהקבצים הקפואים על ידי [`scripts/make_figures.py`](scripts/make_figures.py), והתמונות של הדף הזה על ידי [`assets/brand/make_brand.py`](assets/brand/make_brand.py); שניהם דורשים `matplotlib` 3.11 ומעלה, שאינו חלק מהסביבה הקפואה.

[מחברת Colab](colab/replication.ipynb) מפנה לתג `v1.0.0`, שעדיין אינו קיים; בתא הקוד הראשון יש לשנות את `REF` ל־`v1.0.0-rc1`.

## תוצאות

כל שורה נקראת מהקובץ הקפוא שבעמודה האחרונה; [`docs/findings.md`](docs/findings.md) מפרט ומציג את הגבולות. מחקר 6 תוכנן ולא הורץ.

| מחקר | שאלה | תוצאה | קובץ קפוא |
| --- | --- | --- | --- |
| 1 | האם התאוריה של המאמר משוחזרת בקומיט הנעול של קוד המקור? | 37 מתוך 37 מקרי הבדיקה של קוד המקור עוברים; ההפרש הגדול ביותר מגזירות מחדש בלתי תלויות הוא 5.3e-8 | <code dir="ltr">output/study1/</code> |
| 2 | איזה מזעור בוחר אימון בירידה במדרגה? | כל שמונת השילובים הם `faulty` (תא בקרה אחד נכשל) וכלל ה־80% הוא `undecidable` | `output/study2/decision.json` |
| 2b | האם אופטימום בצורה סגורה חוזה מקודדים ליניאריים עם רעש תצפית? | `formula_verified`: 94 מתוך 96 תאים אינפורמטיביים ו־36 מתוך 36 בקרות שליליות עומדים בכלל המשותף. רק החלק שבין אופנויות: 95 מתוך 96. תאים תיאוריים, מחוץ לפסק הדין: 22 מתוך 24 | `output/study2b/decision.json` |
| 2c | מה מכריע מה מקודד גמיש לומד מזוגות של אותו מצב? | חמש השערות אושרו לפי הכללים הרשומים שלהן (H5 ב־5 מתוך 6 עולמות), סינתטי, משפחת מקודדים אחת; אין אמירה על אופנויות אמיתיות | `output/study2c/decision.json` |
| 3 | מה הספקטרום של גרעין זוגות הכיתובים? (תיאורי) | 29,000 תמונות ו־145,000 כיתובים של Flickr30k; בלי פסק דין | `output/study3/results.json` |
| 4 | האם ביקורת הקריאה משוכפלת? (GPU, שלושה זרעים) | D = 3.13 נקודות, `inconclusive` לפי הטווחים הרשומים; ביקורת ה־10-NN ההדדי משוכפלת | `output/study4/decision.json` |
| 5 | האם המספרים שמצוטטים במאמר נובעים מהכמויות שלו עצמו? | 172 מתוך 185 פריטים ברי־חישוב; 157 מתאימים ו־15 סוטים (13 שקלטים מעוגלים יכולים להסביר, 2 שלא). ארבעה מהמתאימים משתמשים בקלטים שהמאמר אינו מדפיס | `output/study5/results.json` |
| 7 | האם מקודדים שונים בוחרים את אותו תת־מרחב של זיווג הכיתובים? | `the encoder decides` ב־k = 32: R מ־0.224 עד 0.437 בין מקודדים לעומת 0.972 במקרה | `output/study7/results.json` |

</div>

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-he-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-he.svg" width="100%" alt="איור 1: R חזוי מול R נמדד, בקנה מידה לוגריתמי כפול, עם טווח הסבילות הרשום; 94 מתוך 96 תאים אינפורמטיביים ו־36 מתוך 36 בקרות מאשרים">
</picture></p>

<div dir="rtl">

התחזיות הקפואות של R עומדות בכלל המשותף ב־94 מתוך 96 תאים אינפורמטיביים וב־36 מתוך 36 בקרות שליליות. מבין שני התאים שמחוץ לטווח הסבילות, אחד נכשל ב־R שבין אופנויות והאחר ב־R שבין מקודדים של אותה אופנות (מחקר 2b).

</div>

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-he-dark.svg">
  <img src="output/figures/fig2-who-decides-he.svg" width="100%" alt="איור 2: אי־הסכמה בין זרעים מול רעש תצפית בעולמות חלקים וחסרי מבנה, וחיזוי מול מדידה בין אופנויות">
</picture></p>

<div dir="rtl">

(א) בעולמות חסרי מבנה אי־ההסכמה בין זרעים בקצה הנאמן היא מ־0.578 עד 0.628; ברמת הרעש של פער האופרטור הגדול ביותר היא נמוכה יותר מאשר בשני קצות הסריג; (ב) התאים של הטווח בין אופנויות מתאימים לחיזוי האופרטור ב־30 מתוך 30 (מחקר 2c, סינתטי).

</div>

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-he-dark.svg">
  <img src="output/figures/fig3-census-he.svg" width="100%" alt="איור 3: R בין מחציות ב־k = 32 וב־128 מול זיווג מעורבב, ו־R בין התת־מרחבים של שלושה מקודדים מול המקרה">
</picture></p>

<div dir="rtl">

ב־k = 32 זיווג הכיתובים מזהה תת־מרחב בכל אחד משלושה מקודדים קפואים (R בין מחציות בערך 0.04, לעומת בערך 0.72 בזיווג מעורבב), ותת־המרחבים של מקודדים שונים שונים זה מזה: R מ־0.224 עד 0.437 לעומת 0.972 במקרה (מחקר 7).

</div>

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-he-dark.svg">
  <img src="output/figures/fig4-readout-he.svg" width="100%" alt="איור 4: R@1 ו־10-NN הדדי לכל זרע עבור JEPA של מבטים טובים ומודל הטוקן הבא הנקרא ב־[SEP] או בצבירה; D = 3.13 נקודות">
</picture></p>

<div dir="rtl">

קריאת מודל הטוקן הבא ב־[SEP] משאירה D = 3.13 נקודות ל־JEPA של מבטים טובים, לא חד־משמעי לפי הטווח הרשום של 2.0 נקודות; G_s מעל 0.25 בכל זרע; ביקורת ה־10-NN ההדדי משוכפלת (מחקר 4).

</div>

<div dir="rtl">

האיורים משורטטים מהקבצים הקפואים על ידי [`scripts/make_figures.py`](scripts/make_figures.py) בחמש השפות של הדף הזה, וכל טענה שאיור נושא מופיעה בשמה בסקריפט; [`tests/test_figures.py`](tests/test_figures.py) בודק את המספרים שמאחוריהן.

## מה נטען ומה לא

**נטען**

- עבור מקודדים ליניאריים בעולמות הסינתטיים הרשומים, תחזיות שהוקפאו לפני האימון התאימו לאי־ההסכמה בין אופנויות ב־95 מתוך 96 תאים אינפורמטיביים, ו־94 עומדים בכלל המשותף.
- על זיווג הכיתובים של מערך נתונים אחד, שלושה מקודדי טקסט קפואים בוחרים תת־מרחבים שונים ב־k = 32 (R מ־0.224 עד 0.437, לעומת 0.972 במקרה).
- קריאת מודל הטוקן הבא ב־[SEP] מצמצמת את הפער ל־JEPA של מבטים טובים ל־3.13 נקודות; עם שלושה זרעים הכלל הרשום אינו חד־משמעי.
- 157 מתוך 172 הפריטים ברי־החישוב של המאמר שנבחן מתאימים, ארבעה מהם עם קלטים שהוא אינו מדפיס; שתי סטיות אינן מוסברות בעיגול.

**לא נטען**

- **שהמשפט מוכח או מופרך כאן.** מחקר 1 חוזר על בדיקות מספריות של טענותיו; הן אינן הוכחה.
- **שהממצאים חלים על אופנויות אמיתיות או על משפחות מקודדים אחרות.** מחקרים 2b ו־2c סינתטיים; מחקר 2c מכסה משפחת מקודדים אחת.
- **שכיתובים מזהים את התמונה שלהם.** המפקד של מחקר 7 אינו בודק זאת ומכסה את צד הטקסט של מערך נתונים אחד.
- **שמחקר 4 מכריע את ביקורת הקריאה של המאמר.** ב־R@1, שלושה זרעים נותנים בדיקה בעלת עוצמה נמוכה, ופסק הדין הרשום הוא `inconclusive`; רק חלק ה־10-NN ההדדי משוכפל לפי הכלל שלו.
- **דבר מערכת הפוסט־הוק או מהניגודים על טבלה 7 המודפסת.** הם מסומנים כפוסט־הוק ושום טענה אינה נשענת עליהם.
- **מחקר 6.** הוא תוכנן ולא הורץ.

**קפוא, לא ניתן להרצה חוזרת ביט אחר ביט**

- אימון ה־GPU של מחקר 4 (סביבת A100 מתארחת), הסביבות המתארחות עצמן וההורדות מצדדים שלישיים בגרסאות נעולות.
- חותמות הזמן: הן מעידות על תאריכים ואי אפשר ליצור אותן מחדש.
- מטריצות ההטמעה של מחקר 7 נשמרות מחוץ למאגר; ערכי הגיבוב שלהן ב־`output/study7/results.json`.

## שלמות

ערך גיבוב אחד של שרשרת SHA-256, `chain_hash`, חותם את 872 הקבצים הרשומים ב־`output/SHA256SUMS.txt`: קוד, בדיקות, ראיות קפואות ותוצאות קפואות. השובל הציבורי והוכחות OpenTimestamps נבדקים בנפרד, ו־`verify_paper_numbers.py` נמצא מחוץ לחותם. ה־`chain_hash` שלהלן הוא של הגרסה הזאת (נקרא מ־[`output/provenance.json`](output/provenance.json)); הוא משתנה בכל פעם שקובץ חתום משתנה.

</div>

<div dir="ltr">

```text
f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
```

</div>

<div dir="ltr">

```bash
python make_provenance.py --verify          # מחשב מחדש את החותם
shasum -a 256 -c output/SHA256SUMS.txt      # כל קובץ חתום, בכלים סטנדרטיים
python verify_trail.py                      # שובל המחקר הציבורי
python verify_paper_numbers.py              # 169 הרשומות של data/paper_numbers.json
```

</div>

<div dir="rtl">

`verify_trail.py` מציג גם את קובצי המאגר ששונו מאז הרישום האחרון שלהם; הרשימה אינפורמטיבית, והפקודה מסתיימת ב־`research trail verified`. ה־README, המסמכים שב־<code dir="ltr">docs/</code> מלבד השובל, התמונות וההקלטות נמצאים מחוץ לחותם. כדי לבדוק חותמת זמן בעצמך (הלקוח `ots` מותקן ב־`pip install opentimestamps-client`; `ots verify` דורש צומת ביטקוין מקומי; בלעדיו, משווים את שורש Merkle שמציג `ots -v info` לסייר בלוקים ציבורי):

</div>

<div dir="ltr">

```bash
cd timestamps
openssl ts -verify -in preregistration.sha256.tsr -queryfile preregistration.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt    # השורה האחרונה: Verification: OK
ots info preregistration.sha256.ots                        # ההצהרות מוצגות במצב לא מקוון עם `ots info`
ots verify preregistration.sha256.ots
```

</div>

<div dir="rtl">

מה שכל חותמת חותמת מופיע ב־[`timestamps/README.md`](timestamps/README.md); שובל המחקר מוסבר ב־[`docs/research-trail/README.md`](docs/research-trail/README.md).

## תיעוד

| מסמך | על מה הוא עונה |
| --- | --- |
| [`docs/findings.md`](docs/findings.md) | מה מצא כל מחקר, עם הקובץ של כל מספר |
| [<code dir="ltr">docs/adr/</code>](docs/adr/README.md) | מדוע המאגר בנוי כך: שבע עשרה רשומות החלטה |
| [`docs/kit.md`](docs/kit.md) | איך להריץ את מפקד הכיתובים על הנתונים שלך (פוסט־הוק) |
| [`docs/code-reference.md`](docs/code-reference.md) | קובץ אחר קובץ: מטרה, קלטים ופלטים של הקוד החתום |
| [<code dir="ltr">docs/research-trail/</code>](docs/research-trail/README.md) | ההיטל הציבורי של שובל המחקר המשורשר בגיבוב |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | מה ניתן להריץ מחדש, מה לא, ושני החותמות |
| [`timestamps/README.md`](timestamps/README.md) | מה כל חותמת זמן חותמת ואיך לאמת אותה |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | איך לדווח על שגיאה או להציע תיקון |
| [`SECURITY.md`](SECURITY.md) | איך לדווח על בעיית אבטחה |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | כללי ההשתתפות, בחמש שפות |

מסמכי המחקר שב־<code dir="ltr">docs/</code>, הרישומים המוקדמים והפלטים הקפואים באנגלית בלבד: מסמך מתוארך וקובץ קפוא אינם מתורגמים.

</div>

## מבנה

<div dir="ltr">

```text
code/lantern/ החבילה: תאוריה, המחקרים, ערכת הפוסט־הוק
scripts/      הסקריפטים שהריצו כל מחקר; איורים כקוד
tests/        כללי ההחלטה והמספרים הרשומים, כטענות בדיקה
data/         רישומים מוקדמים, תיקונים, תחזיות קפואות, ארטה
output/       תוצאות קפואות, החותם, האיורים
timestamps/   הוכחות OpenTimestamps ו־RFC 3161
bundles/      עותקי קוד של הרצות רשומות, עם גיבוב לפני ההרצה (למחקר 4 אין)
docs/         ממצאים, הערכה, מדריך הקוד, רשומות החלטה, שובל המחקר
colab/        מחברת שחזור (נפתחת ב־Google Colab) ומחברות מחקרים 2 ו־4
assets/       באנר, כרטיסים, איורים לדפים כהים, סימן המעבדה, הקלטות מסוף
run_all.py, make_provenance.py, verify_trail.py, verify_paper_numbers.py
```

</div>

<div dir="rtl">

## מחבר

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

<div dir="rtl">

**Carlos Ulisses Flores** — Codex Hash Research Laboratory (Codex Hash Ltda.)

</div>

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/Website-ulissesflores.com-1f6feb)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes%20CV-CNPq-0a7d3c)](http://lattes.cnpq.br/6905246706890561)

<div dir="rtl">

## ציטוט

יש לצטט את התוכנה כך. [`CITATION.cff`](CITATION.cff) מכיל את מטא־נתוני הציטוט בפורמט שכלי ציטוט קוראים.

</div>

<div dir="ltr">

```bibtex
@software{flores2026lantern,
  author  = {Flores, Carlos Ulisses},
  title   = {Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show},
  year    = {2026},
  version = {1.0.0-rc1},
  doi     = {10.5281/zenodo.25534303},
  url     = {https://github.com/ulissesflores/who-holds-the-lantern}
}
```

</div>

<div dir="rtl">

## רישיון

קוד המקור תחת **Apache-2.0** ([`LICENSE`](LICENSE)); מסמכים, נתונים, איורים ופלטים קפואים תחת **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)). סימן המעבדה ב־<code dir="ltr">assets/brand/</code> נמצא מחוץ לשני הרישיונות. חומר ותנאים של צדדים שלישיים ב־[`NOTICE`](NOTICE); [`REUSE.toml`](REUSE.toml) מצהיר על המדיניות קובץ אחר קובץ.

## מקורות עוגן

- המאמר שנבחן: <https://arxiv.org/abs/2610.39302>
- התיקון שעליו הוא נשען: <https://arxiv.org/abs/2611.16182>
- קוד המקור: <https://github.com/galilai-group/prh-proof>
- OpenTimestamps: <https://opentimestamps.org>
- FreeTSA (RFC 3161): <https://freetsa.org>

</div>
