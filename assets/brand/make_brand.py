# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Draw the README pictures as code, in the five languages of the READMEs, light and dark.

Summary
-------
Banner, findings cards and dark-theme figures for the five READMEs (en, pt-BR, es, it, he;
Hebrew is drawn mirrored, right to left), plus the dark version of the laboratory lockup. Every
number in a picture is read from a frozen file of this repository and none is typed here.

Claim map (no picture without a claim)
--------------------------------------
- ``banner-<lang>-{light,dark}.svg``: the question of the registered studies and no result. The
  three rays name what each group of studies varies: pairing, geometry and noise (Studies 2,
  2b, 2c), which encoder reads the captions (Study 7), where the representation is read
  (Study 4). The footer count of studies is the number of ``output/study<N>[b|c]`` folders.
- ``findings-<lang>-{light,dark}.svg``: four results, each read from its frozen file. Study 2b:
  94 of 96 informative cells pass the registered rule, which asks for at least 19 of 20
  converged pairs and for two R errors within the tolerance, the cross-modal one and
  the one between encoders of one modality; the cross-modal part alone holds in 95
  (``output/study2b/decision.json``: ``informative_cells[*].{confirms, error_AB, R_pred_AB}``,
  ``verdict``). Study 7: three frozen text encoders single out different subspaces of the same
  caption pairing, R .224 to .437 against about .972 at chance, k = 32
  (``output/study7/results.json``: ``cross_map.32.R``, ``cross_map.32.chance_permuted_images``,
  ``C4_summary_k32``). Study 4: reading the next-token model at [SEP] instead of pooling raises
  R@1 from 13.9 to 22.0, against 25.2 for the good-view JEPA, D = 3.13 points, inconclusive under
  the registered rule (``output/study4/decision.json``: ``runs[*].primary_R@1``,
  ``runs[*].pooled_R@1``, ``D_points``, ``verdict_D``). Study 5: 157 of 172 recomputable items of
  the evaluated paper match, four with inputs it does not print (``output/study5/results.json``:
  ``summary``). ``tests/test_brand.py`` locks these numbers except the 95 and the four, which are
  computed here from the files. Nothing exploratory or post hoc is a headline.
- ``assets/figures/<figure>-<lang>-dark.svg``: the four figures of the article drawn for a dark
  page, by the sealed ``scripts/make_figures.py`` (imported unchanged; every number is read there
  from the frozen files) with the ink and accent colours swapped. The light pages use the files
  of ``output/figures/`` directly.
- ``lab-lockup-dark.png``: the Codex Hash Research Laboratory mark for dark backgrounds, derived
  from the original ``lab-lockup-light.png`` (black strokes take the dark-theme ink).

Inputs
------
``output/study2b/decision.json``, ``output/study4/decision.json``, ``output/study5/results.json``,
``output/study7/results.json``, the folder names under ``output/``, ``scripts/make_figures.py``
(with the frozen files it reads) and ``assets/brand/lab-lockup-light.png``.

Outputs
-------
Deterministic SVG files (text as outlines, fixed hash salt, no dates) in ``assets/brand/`` and
``assets/figures/``, and ``assets/brand/lab-lockup-dark.png``. Colours follow the Okabe-Ito
palette of the figures (colour-blind safe). Hebrew text needs matplotlib 3.11 or newer, which
ships a bidirectional text layout.

How to run
----------
``uv run --project . --python 3.12 --with matplotlib python assets/brand/make_brand.py``

Status
------
Presentation tooling for the READMEs; not an analysis. No number is computed here that is not
already in a frozen output.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
https://github.com/ulissesflores/who-holds-the-lantern
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIGURES = ROOT / "assets" / "figures"
RLM = "‏"
LRI, PDI = "⁦", "⁩"
STUDY_DIR = re.compile(r"^study\d+[bc]?$")

THEMES = {
    "light": {
        "bg": "#F6F8FA",
        "card": "#FFFFFF",
        "ink": "#0B1B2B",
        "muted": "#566574",
        "line": "#D0D7DE",
        "blue": "#0072B2",
        "vermillion": "#D55E00",
        "green": "#009E73",
        "orange": "#E69F00",
        "text_blue": "#005F92",
        "text_verm": "#B04D00",
    },
    "dark": {
        "bg": "#0D1117",
        "card": "#161B22",
        "ink": "#E6EDF3",
        "muted": "#9BA7B4",
        "line": "#30363D",
        "blue": "#56B4E9",
        "vermillion": "#F08A4B",
        "green": "#2FC9A0",
        "orange": "#E69F00",
        "text_blue": "#56B4E9",
        "text_verm": "#F08A4B",
    },
}

#: Words of the files that appear as a verdict in a card; a value not listed stops the script.
VERDICTS = {"formula_verified": "v_formula", "the encoder decides": "v_encoder"}

LANGS = {
    "en": {
        "bar_names": ("pooled", "[SEP]", "JEPA"),
        "legend5": ("match", "differ, rounding can explain", "differ, not explained"),
        "legend7": ("measured", "chance"),
        "dec": ".",
        "zero": False,
        "rtl": False,
        "arrow": "→",
        "of": "of",
        "kicker": "Codex Hash Research Laboratory  ·  an evaluation of arXiv:2610.39302",
        "title": "Who Holds the Lantern?",
        "subtitle": (
            "What Balestriero and LeCun's Platonic Theorem Proves,",
            "and What the Shadows Do Not Show",
        ),
        "thesis": (
            "Eight registered studies ask what the convergence promised by the theorem",
            "depends on: the pairing, the rendering geometry, the observation noise, the",
            "encoder that reads the captions and where the representation is read.",
        ),
        "rays": (
            ("pairing, geometry and noise", "Studies 2, 2b, 2c"),
            ("which encoder reads", "Study 7"),
            ("where the representation is read", "Study 4"),
        ),
        "footer": "{n} studies registered before they ran  ·  OpenTimestamps and RFC 3161  ·  "
        "public hash-chained trail",
        "study": "STUDY",
        "cards": (
            (
                "Informative cells passing the joint",
                "rule, predicted before training.",
                "Cross-modal part alone: {ab}.",
            ),
            (
                "Three frozen text encoders pick",
                "different subspaces of one caption",
                "pairing (k = 32). Chance: {chance}.",
            ),
            (
                "Next-token model read at [SEP]",
                "instead of pooled (mean of three",
                "seeds). Good-view JEPA: {jepa}.",
            ),
            (
                "Recomputable items of the",
                "evaluated paper that match; {un} of",
                "them use inputs it does not print.",
            ),
        ),
        "v_formula": "formula verified",
        "v_encoder": "the encoder decides",
        "v_d": "D = {d} points, inconclusive",
        "v_five": "{u} not explained by rounding",
    },
    "pt-BR": {
        "bar_names": ("pela média", "[SEP]", "JEPA"),
        "legend5": ("conferem", "diferem, cabe no arredondamento", "diferem, sem explicação"),
        "legend7": ("medido", "acaso"),
        "dec": ",",
        "zero": False,
        "rtl": False,
        "arrow": "→",
        "of": "de",
        "kicker": "Codex Hash Research Laboratory  ·  uma avaliação de arXiv:2610.39302",
        "title": "Quem segura a lanterna?",
        "subtitle": (
            "O que o teorema platônico de Balestriero e LeCun prova,",
            "e o que as sombras não mostram",
        ),
        "thesis": (
            "Oito estudos registrados perguntam de que depende a convergência que o",
            "teorema promete: o pareamento, a geometria da renderização, o ruído de",
            "observação, o codificador que lê as legendas e onde a representação é lida.",
        ),
        "rays": (
            ("pareamento, geometria e ruído", "Estudos 2, 2b, 2c"),
            ("qual codificador lê", "Estudo 7"),
            ("onde a representação é lida", "Estudo 4"),
        ),
        "footer": "{n} estudos registrados antes de rodar  ·  OpenTimestamps e RFC 3161  ·  "
        "trilha pública encadeada por hash",
        "study": "ESTUDO",
        "cards": (
            (
                "Células informativas que passam na",
                "regra conjunta, previstas antes do",
                "treino. Só entre modalidades: {ab}.",
            ),
            (
                "Três codificadores congelados",
                "escolhem subespaços diferentes do",
                "pareamento (k = 32). Acaso: {chance}.",
            ),
            (
                "Próximo token lido em [SEP], não pela",
                "média (três sementes). JEPA de",
                "boas vistas: {jepa}.",
            ),
            (
                "Itens recalculáveis do artigo",
                "avaliado que conferem; {un} deles",
                "usam entradas que ele não imprime.",
            ),
        ),
        "v_formula": "fórmula verificada",
        "v_encoder": "o codificador decide",
        "v_d": "D = {d} pontos, inconclusivo",
        "v_five": "{u} sem explicação por arredondamento",
    },
    "es": {
        "bar_names": ("por la media", "[SEP]", "JEPA"),
        "legend5": ("coinciden", "difieren, cabe en el redondeo", "difieren, sin explicación"),
        "legend7": ("medido", "azar"),
        "dec": ",",
        "zero": False,
        "rtl": False,
        "arrow": "→",
        "of": "de",
        "kicker": "Codex Hash Research Laboratory  ·  una evaluación de arXiv:2610.39302",
        "title": "¿Quién sostiene la linterna?",
        "subtitle": (
            "Lo que demuestra el teorema platónico de Balestriero y LeCun,",
            "y lo que las sombras no muestran",
        ),
        "thesis": (
            "Ocho estudios registrados preguntan de qué depende la convergencia que promete",
            "el teorema: el emparejamiento, la geometría del renderizado, el ruido de observación,",
            "el codificador que lee las descripciones y dónde se lee la representación.",
        ),
        "rays": (
            ("emparejamiento, geometría y ruido", "Estudios 2, 2b, 2c"),
            ("qué codificador lee", "Estudio 7"),
            ("dónde se lee la representación", "Estudio 4"),
        ),
        "footer": "{n} estudios registrados antes de ejecutarse  ·  OpenTimestamps y RFC 3161  ·  "
        "rastro público encadenado por hash",
        "study": "ESTUDIO",
        "cards": (
            (
                "Celdas informativas que cumplen la",
                "regla conjunta, predichas antes de",
                "entrenar. Solo entre modalidades: {ab}.",
            ),
            (
                "Tres codificadores congelados eligen",
                "subespacios distintos del mismo",
                "emparejamiento (k = 32). Azar: {chance}.",
            ),
            (
                "Siguiente token leído en [SEP], no por",
                "la media (tres semillas). JEPA de",
                "buenas vistas: {jepa}.",
            ),
            (
                "Elementos recalculables del artículo",
                "evaluado que coinciden; {un} de ellos",
                "usan entradas que no imprime.",
            ),
        ),
        "v_formula": "fórmula verificada",
        "v_encoder": "el codificador decide",
        "v_d": "D = {d} puntos, no concluyente",
        "v_five": "{u} sin explicar por redondeo",
    },
    "it": {
        "bar_names": ("per media", "[SEP]", "JEPA"),
        "legend5": (
            "coincidono",
            "differiscono, entro l'arrotondamento",
            "differiscono, senza spiegazione",
        ),
        "legend7": ("misurato", "caso"),
        "dec": ",",
        "zero": False,
        "rtl": False,
        "arrow": "→",
        "of": "su",
        "kicker": "Codex Hash Research Laboratory  ·  una valutazione di arXiv:2610.39302",
        "title": "Chi regge la lanterna?",
        "subtitle": (
            "Che cosa dimostra il teorema platonico di Balestriero e LeCun,",
            "e che cosa le ombre non mostrano",
        ),
        "thesis": (
            "Otto studi registrati chiedono da che cosa dipende la convergenza promessa",
            "dal teorema: l'abbinamento, la geometria del rendering, il rumore di osservazione,",
            "il codificatore che legge le didascalie e dove si legge la rappresentazione.",
        ),
        "rays": (
            ("abbinamento, geometria e rumore", "Studi 2, 2b, 2c"),
            ("quale codificatore legge", "Studio 7"),
            ("dove si legge la rappresentazione", "Studio 4"),
        ),
        "footer": "{n} studi registrati prima di essere eseguiti  ·  OpenTimestamps e RFC 3161  ·  "
        "traccia pubblica concatenata da hash",
        "study": "STUDIO",
        "cards": (
            (
                "Celle informative che superano la",
                "regola congiunta, previste prima di",
                "addestrare. Solo tra modalità: {ab}.",
            ),
            (
                "Tre codificatori congelati scelgono",
                "sottospazi diversi dello stesso",
                "abbinamento (k = 32). Caso: {chance}.",
            ),
            (
                "Modello del token successivo letto",
                "in [SEP], non per media (media di",
                "tre semi). JEPA buone viste: {jepa}.",
            ),
            (
                "Voci ricalcolabili dell'articolo",
                "valutato che coincidono; {un} di esse",
                "usano dati che non stampa.",
            ),
        ),
        "v_formula": "formula verificata",
        "v_encoder": "decide il codificatore",
        "v_d": "D = {d} punti, non conclusivo",
        "v_five": "{u} non spiegate dall'arrotondamento",
    },
    "he": {
        "bar_names": ("צבירה", "[SEP]", "JEPA"),
        "legend5": ("מתאימים", "נבדלים, העיגול יכול להסביר", "נבדלים, ללא הסבר"),
        "legend7": ("נמדד", "מקרה"),
        "dec": ".",
        "zero": True,
        "rtl": True,
        "arrow": "←",
        "of": "מתוך",
        "kicker": "Codex Hash Research Laboratory  ·  הערכה של arXiv:2610.39302",
        "title": "מי מחזיק בפנס?",
        "subtitle": (
            "מה שהמשפט האפלטוני של Balestriero ושל LeCun מוכיח,",
            "ומה שהצללים אינם מראים",
        ),
        "thesis": (
            "שמונה מחקרים רשומים שואלים במה תלויה ההתכנסות שהמשפט",
            "מבטיח: הזיווג, גאומטריית הרינדור, רעש התצפית, המקודד",
            "שקורא את הכיתובים והיכן נקרא הייצוג.",
        ),
        "rays": (
            ("זיווג, גאומטריה ורעש", f"מחקרים {LRI}2, 2b, 2c{PDI}"),
            ("איזה מקודד קורא", "מחקר 7"),
            ("היכן נקרא הייצוג", "מחקר 4"),
        ),
        "footer": "{n} מחקרים נרשמו לפני שהורצו  ·  OpenTimestamps ו-RFC 3161  ·  "
        "שובל ציבורי משורשר בגיבוב",
        "study": "מחקר",
        "cards": (
            (
                "תאים אינפורמטיביים שעומדים בכלל",
                "הרשום, עם תחזיות שהוקפאו לפני",
                "האימון. רק החלק שבין אופנויות: {ab}.",
            ),
            (
                "שלושה מקודדי טקסט קפואים בוחרים",
                "תת-מרחבים שונים של אותו זיווג",
                f"כיתובים ({LRI}k = 32{PDI}). מקרה: {{chance}}.",
            ),
            (
                "מודל הטוקן הבא נקרא ב-[SEP], לא",
                "בצבירה (ממוצע של שלושה זרעים).",
                "JEPA מבטים טובים: {jepa}.",
            ),
            (
                "פריטים בני-חישוב במאמר שנבחן",
                "המתאימים; {un} מהם משתמשים",
                "בקלטים שהוא אינו מדפיס.",
            ),
        ),
        "v_formula": "הנוסחה אומתה",
        "v_encoder": "המקודד מכריע",
        "v_d": f"{LRI}D = {{d}}{PDI} נקודות, לא חד-משמעי",
        "v_five": "{u} שאינם מוסברים בעיגול",
    },
}


def read_json(rel):
    """Read a JSON file of the repository.

    Parameters
    ----------
    rel : str
        Path relative to the repository root.

    Returns
    -------
    dict or list
        The parsed document.
    """
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def mean_points(values):
    """Mean of a list of fractions, in percentage points.

    Parameters
    ----------
    values : list of float
        Fractions (R@1 of the three seeds).

    Returns
    -------
    float
        ``100 * mean``.
    """
    return 100 * sum(values) / len(values)


def facts():
    """Read every number the pictures show from the frozen files.

    Returns
    -------
    dict
        ``cells``: confirmation flag of each informative Study 2b cell, in file order;
        ``ab``: cells whose cross-modal part alone is within the registered tolerance,
        max(0.003, 0.05 times the prediction); ``verdict_2b``; ``rows7``:
        (measured R, chance) of the three map pairs at k = 32;
        ``c4``; ``r1``: mean R@1 in points of the pooled read-out, the [SEP] read-out and the
        JEPA; ``D``; ``verdict_D``; ``match``, ``recomputable``, ``unexplained``,
        ``unprinted``: Study 5 counts; ``studies``: number of study folders under ``output/``.

    Raises
    ------
    AssertionError
        If a decision file does not have the shape this script expects.
    """
    d2b = read_json("output/study2b/decision.json")
    d7 = read_json("output/study7/results.json")
    d4 = read_json("output/study4/decision.json")
    d5 = read_json("output/study5/results.json")["summary"]
    block = d7["cross_map"]["32"]
    rows7 = []
    for a, b in (("tfidf_svd", "bert_mean"), ("tfidf_svd", "jepa_cls"), ("bert_mean", "jepa_cls")):
        chance = (block["chance_permuted_images"][a] + block["chance_permuted_images"][b]) / 2
        rows7.append((block["R"][a][b], chance))
    runs = d4["runs"]
    jepa = [r["primary_R@1"] for r in runs if r["arm"] == "jepa"]
    ntp = [r for r in runs if r["arm"] == "ntp"]
    assert len(jepa) == len(ntp) == 3
    studies = [p for p in (ROOT / "output").iterdir() if STUDY_DIR.match(p.name)]
    return {
        "cells": [bool(c["confirms"]) for c in d2b["informative_cells"]],
        "ab": sum(
            c["error_AB"] <= max(0.003, 0.05 * c["R_pred_AB"]) for c in d2b["informative_cells"]
        ),
        "verdict_2b": d2b["verdict"],
        "rows7": rows7,
        "c4": d7["C4_summary_k32"],
        "r1": {
            "pooled": mean_points([r["pooled_R@1"] for r in ntp]),
            "sep": mean_points([r["primary_R@1"] for r in ntp]),
            "jepa": mean_points(jepa),
        },
        "D": d4["D_points"],
        "verdict_D": d4["verdict_D"],
        "match": d5["match"],
        "recomputable": d5["recomputable"],
        "unexplained": d5["divergence_not_explained"],
        "unprinted": d5["match_using_unprinted_inputs"],
        "studies": len(studies),
    }


def num(x, lang, decimals=None, bounded=False):
    """Format a number with the decimal mark of a language.

    Parameters
    ----------
    x : float
        Value to print.
    lang : str
        Key of ``LANGS``.
    decimals : int, optional
        Digits after the mark; the shortest ``%g`` form when omitted.
    bounded : bool, default False
        Drop the leading zero of a quantity bounded by 1 (APA 7), except in Hebrew, which keeps
        it because a bare leading period detaches from its number in a right-to-left line.

    Returns
    -------
    str
        The formatted number, wrapped in a left-to-right isolate when the language is
        right to left so that it keeps its own order inside a Hebrew sentence.
    """
    spec = LANGS[lang]
    text = f"{x:.{decimals}f}" if decimals is not None else f"{x:g}"
    if bounded and not spec["zero"] and text.startswith("0."):
        text = text[1:]
    text = text.replace(".", spec["dec"])
    return f"{LRI}{text}{PDI}" if spec["rtl"] else text


class Canvas:
    """A figure whose axes span the whole canvas in points, drawn from the left or the right.

    With ``rtl`` true every x coordinate is mirrored (``x -> width - x``) and the horizontal
    alignment flips, so one layout serves Hebrew too.

    Parameters
    ----------
    width, height : int
        Canvas size in points (one unit is one point, so font sizes share the scale).
    color : str
        Background colour.
    rtl : bool
        Draw mirrored, right to left.
    """

    def __init__(self, width, height, color, rtl=False):
        """Create the figure and its full-canvas axes (see the class docstring)."""
        self.fig = plt.figure(figsize=(width / 72, height / 72), facecolor=color)
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)
        self.ax.axis("off")
        self.width, self.rtl = width, rtl

    def mx(self, x):
        """Mirror an x coordinate of the left-to-right layout when ``rtl``.

        Parameters
        ----------
        x : float
            Coordinate in the left-to-right layout.

        Returns
        -------
        float
            Coordinate on the canvas.
        """
        return self.width - x if self.rtl else x

    def box(self, x, y, w, h, radius=0, **kw):
        """Draw a rounded rectangle.

        Parameters
        ----------
        x, y : float
            Lower-left corner in the left-to-right layout.
        w, h : float
            Width and height.
        radius : float
            Corner radius.
        **kw
            Passed to ``FancyBboxPatch``.
        """
        left = self.mx(x) - (w if self.rtl else 0)
        style = f"round,pad=0,rounding_size={radius}" if radius else "square,pad=0"
        self.ax.add_patch(FancyBboxPatch((left, y), w, h, boxstyle=style, **kw))

    def circle(self, x, y, r, **kw):
        """Draw a circle.

        Parameters
        ----------
        x, y : float
            Centre in the left-to-right layout.
        r : float
            Radius.
        **kw
            Passed to ``Circle``.
        """
        self.ax.add_patch(Circle((self.mx(x), y), r, **kw))

    def poly(self, points, **kw):
        """Draw a polygon.

        Parameters
        ----------
        points : list of tuple
            Vertices in the left-to-right layout.
        **kw
            Passed to ``Polygon``.
        """
        self.ax.add_patch(Polygon([(self.mx(px), py) for px, py in points], **kw))

    def arc(self, x, y, w, h, **kw):
        """Draw the upper half of an ellipse (the handle of the lantern).

        Parameters
        ----------
        x, y : float
            Centre in the left-to-right layout.
        w, h : float
            Full width and height of the ellipse.
        **kw
            Passed to ``Arc``.
        """
        self.ax.add_patch(Arc((self.mx(x), y), w, h, theta1=0, theta2=180, **kw))

    def segment(self, x0, y0, x1, y1, **kw):
        """Draw a straight line.

        Parameters
        ----------
        x0, y0, x1, y1 : float
            Ends in the left-to-right layout.
        **kw
            Passed to ``Axes.plot``.
        """
        self.ax.plot([self.mx(x0), self.mx(x1)], [y0, y1], solid_capstyle="round", **kw)

    def text(self, x, y, s, maxw=None, ha="left", **kw):
        """Write ``s`` at (x, y); shrink the font if it is wider than ``maxw`` points.

        Parameters
        ----------
        x, y : float
            Anchor point in the left-to-right layout.
        s : str
            Text; in a right-to-left layout every line starts with a right-to-left mark.
        maxw : float, optional
            Maximum width in points; translations differ in length and must not overflow.
        ha : str
            Horizontal alignment (``left``, ``right`` or ``center``), flipped when ``rtl``.
        **kw
            Passed to ``Axes.text``.

        Returns
        -------
        matplotlib.text.Text
            The text artist.
        """
        if self.rtl:
            s = "\n".join(RLM + line for line in s.split("\n"))
            ha = {"left": "right", "right": "left"}.get(ha, ha)
            kw.setdefault("multialignment", ha)
        t = self.ax.text(self.mx(x), y, s, ha=ha, **kw)
        if maxw:
            width = t.get_window_extent(self.fig.canvas.get_renderer()).width * 72 / self.fig.dpi
            if width > maxw:
                t.set_fontsize(t.get_fontsize() * maxw / width * 0.98)
        return t

    def save(self, path, color):
        """Write the SVG with no date in its metadata and close the figure.

        Parameters
        ----------
        path : pathlib.Path
            Output file.
        color : str
            Background colour.
        """
        self.fig.savefig(path, format="svg", facecolor=color, metadata={"Date": None})
        plt.close(self.fig)


def lantern(c, x, y, t):
    """Draw the lantern of the banner: glow, handle, cap, glass, flame and base.

    Parameters
    ----------
    c : Canvas
        Canvas to draw on.
    x, y : float
        Centre of the glass in the left-to-right layout.
    t : dict
        Theme colours.
    """
    for r, alpha in ((128, 0.05), (98, 0.08), (72, 0.13)):
        c.circle(x, y, r, fc=t["orange"], ec="none", alpha=alpha)
    c.arc(x, y + 62, 44, 56, ec=t["ink"], lw=3.2, fill=False)
    c.poly(
        [(x - 50, y + 54), (x + 50, y + 54), (x + 31, y + 76), (x - 31, y + 76)],
        fc=t["ink"],
        ec="none",
    )
    c.box(x - 40, y - 54, 80, 108, 12, fc=t["orange"], ec=t["ink"], lw=3, alpha=0.95)
    for dx in (-13, 13):
        c.segment(x + dx, y - 54, x + dx, y + 54, color=t["ink"], lw=1.6, alpha=0.55)
    c.poly([(x, y + 30), (x + 14, y - 8), (x, y - 30), (x - 14, y - 8)], fc="#FFFFFF", ec="none")
    c.box(x - 50, y - 74, 100, 22, 6, fc=t["ink"], ec="none")


def banner(lang, theme, out, data):
    """Draw the README banner for one language and theme.

    Parameters
    ----------
    lang : str
        Key of ``LANGS``.
    theme : str
        ``light`` or ``dark``.
    out : pathlib.Path
        Folder to write ``banner-<lang>-<theme>.svg`` into.
    data : dict
        Output of :func:`facts`.
    """
    spec, t = LANGS[lang], THEMES[theme]
    c = Canvas(1280, 380, t["bg"], spec["rtl"])
    c.text(64, 334, spec["kicker"], maxw=660, color=t["muted"], fontsize=13)
    c.text(64, 262, spec["title"], maxw=640, color=t["ink"], fontsize=54, fontweight="bold")
    for i, line in enumerate(spec["subtitle"]):
        c.text(64, 222 - 24 * i, line, maxw=660, color=t["ink"], fontsize=16.5)
    for i, line in enumerate(spec["thesis"]):
        c.text(64, 150 - 24 * i, line, maxw=660, color=t["text_blue"], fontsize=16.5)
    c.text(
        64, 40, spec["footer"].format(n=data["studies"]), maxw=1150, color=t["muted"], fontsize=12.5
    )
    lx, ly = 805, 200
    lantern(c, lx, ly, t)
    rows = (290, 200, 110)
    for (phrase, ref), y, colour in zip(
        spec["rays"], rows, ("blue", "green", "vermillion"), strict=True
    ):
        c.segment(lx + 42, ly + (y - ly) * 0.1, 914, y, color=t[colour], lw=2.2, alpha=0.9)
        c.circle(922, y, 8, fc=t[colour], ec=t["bg"], lw=2)
        c.text(944, y + 2, phrase, maxw=290, color=t["ink"], fontsize=16, fontweight="bold")
        c.text(944, y - 22, ref, maxw=290, color=t["muted"], fontsize=13)
    c.save(out / f"banner-{lang}-{theme}.svg", t["bg"])


def findings(lang, theme, out, data):
    """Draw the four findings cards for one language and theme.

    Parameters
    ----------
    lang : str
        Key of ``LANGS``.
    theme : str
        ``light`` or ``dark``.
    out : pathlib.Path
        Folder to write ``findings-<lang>-<theme>.svg`` into.
    data : dict
        Output of :func:`facts`.

    Raises
    ------
    KeyError
        If a verdict word of a frozen file has no translation here.
    """
    spec, t = LANGS[lang], THEMES[theme]
    c = Canvas(1280, 420, t["bg"], spec["rtl"])
    verdict_2b = spec[VERDICTS[data["verdict_2b"]]]
    verdict_7 = spec[VERDICTS[data["c4"]]]
    assert data["verdict_D"] == "inconclusive"
    rows7, r1 = data["rows7"], data["r1"]
    k, n = sum(data["cells"]), len(data["cells"])
    lo, hi = min(v for v, _ in rows7), max(v for v, _ in rows7)
    chance = sum(ch for _, ch in rows7) / 3
    cards = (
        ("2b", f"{num(k, lang)} {spec['of']} {num(n, lang)}", verdict_2b),
        ("7", f"{num(lo, lang, 3, True)}–{num(hi, lang, 3, True)}", verdict_7),
        (
            "4",
            f"{num(r1['pooled'], lang, 1)} {spec['arrow']} {num(r1['sep'], lang, 1)}",
            spec["v_d"].format(d=num(data["D"], lang, 2)),
        ),
        (
            "5",
            f"{num(data['match'], lang)} {spec['of']} {num(data['recomputable'], lang)}",
            spec["v_five"].format(u=num(data["unexplained"], lang)),
        ),
    )
    captions = [
        "\n".join(s).format(
            chance=num(chance, lang, 3, True),
            jepa=num(r1["jepa"], lang, 1),
            ab=num(data["ab"], lang),
            un=num(data["unprinted"], lang),
        )
        for s in spec["cards"]
    ]
    top = 390
    for i, ((study, big, verdict), caption) in enumerate(zip(cards, captions, strict=True)):
        x = 40 + i * 305
        c.box(x, 30, 285, 360, 12, fc=t["card"], ec=t["line"], lw=1.6)
        c.text(
            x + 22,
            top - 36,
            f"{spec['study']} {study}",
            maxw=241,
            color=t["text_blue"],
            fontsize=13,
            fontweight="bold",
        )
        c.text(x + 22, top - 92, big, maxw=241, color=t["ink"], fontsize=36, fontweight="bold")
        c.text(
            x + 22,
            top - 112,
            caption,
            maxw=250,
            color=t["ink"],
            fontsize=12.5,
            va="top",
            linespacing=1.4,
        )
        c.segment(x + 22, 70, x + 263, 70, color=t["line"], lw=1)
        c.text(
            x + 22, 46, verdict, maxw=241, color=t["text_verm"], fontsize=12.5, fontweight="bold"
        )
        graphic = (cells_grid, scale_rows, read_bars, split_bar)[i]
        graphic(c, x + 22, t, data, {**spec, "lang": lang})
    c.save(out / f"findings-{lang}-{theme}.svg", t["bg"])


def cells_grid(c, x, t, data, spec):
    """Draw one square per informative Study 2b cell; the cells that do not confirm stand out.

    Parameters
    ----------
    c : Canvas
        Canvas to draw on.
    x : float
        Left edge of the graphic in the left-to-right layout.
    t : dict
        Theme colours.
    data : dict
        Output of :func:`facts`.
    spec : dict
        Texts of the language (unused here: the squares carry no words).
    """
    for i, ok in enumerate(data["cells"]):
        col, row = i % 16, i // 16
        colour = t["blue"] if ok else t["vermillion"]
        c.box(x + col * 15, 176 - row * 15, 11, 11, 2, fc=colour, ec="none")


def scale_rows(c, x, t, data, spec):
    """Draw, for each pair of encoders at k = 32, the measured R and the chance reference.

    Parameters
    ----------
    c : Canvas
        Canvas to draw on.
    x : float
        Left edge of the graphic in the left-to-right layout.
    t : dict
        Theme colours.
    data : dict
        Output of :func:`facts`.
    spec : dict
        Texts of the language (``legend7``).
    """
    width = 241
    for y, (value, chance) in zip((180, 158, 136), data["rows7"], strict=True):
        c.segment(x + value * width, y, x + chance * width, y, color=t["muted"], lw=1)
        c.circle(x + value * width, y, 6, fc=t["blue"], ec="none")
        c.circle(x + chance * width, y, 6, fc=t["card"], ec=t["vermillion"], lw=1.8)
    c.segment(x, 116, x + width, 116, color=t["line"], lw=1)
    for v in (0, 1):
        c.segment(x + v * width, 112, x + v * width, 120, color=t["muted"], lw=1)
        c.text(x + v * width, 98, str(v), ha="center", color=t["muted"], fontsize=10.5)
    measured, chance_word = spec["legend7"]
    c.circle(x + 6, 82, 5, fc=t["blue"], ec="none")
    c.text(x + 18, 78, measured, maxw=90, color=t["muted"], fontsize=11)
    c.circle(x + 126, 82, 5, fc=t["card"], ec=t["vermillion"], lw=1.6)
    c.text(x + 138, 78, chance_word, maxw=100, color=t["muted"], fontsize=11)


def read_bars(c, x, t, data, spec):
    """Draw the mean R@1 of the pooled read-out, the [SEP] read-out and the good-view JEPA.

    Parameters
    ----------
    c : Canvas
        Canvas to draw on.
    x : float
        Left edge of the graphic in the left-to-right layout.
    t : dict
        Theme colours.
    data : dict
        Output of :func:`facts`.
    spec : dict
        Texts of the language (``bar_names``).
    """
    top = max(data["r1"].values())
    rows = ((156, "pooled", "muted"), (120, "sep", "vermillion"), (84, "jepa", "blue"))
    for (y, key, colour), name in zip(rows, spec["bar_names"], strict=True):
        width = 190 * data["r1"][key] / top
        c.text(x, y + 20, name, maxw=200, color=t["muted"], fontsize=11)
        c.box(x, y, width, 14, 3, fc=t[colour], ec="none")
        c.text(
            x + width + 8,
            y + 1,
            num(data["r1"][key], spec["lang"], 1),
            color=t["ink"],
            fontsize=12,
            fontweight="bold",
        )


def split_bar(c, x, t, data, spec):
    """Draw the 172 recomputable numbers as one bar: match, rounding, not explained.

    Parameters
    ----------
    c : Canvas
        Canvas to draw on.
    x : float
        Left edge of the graphic in the left-to-right layout.
    t : dict
        Theme colours.
    data : dict
        Output of :func:`facts`.
    spec : dict
        Texts of the language (``legend5``).
    """
    total = data["recomputable"]
    diverge = total - data["match"]
    parts = (
        (data["match"], "blue"),
        (diverge - data["unexplained"], "orange"),
        (data["unexplained"], "vermillion"),
    )
    left = x
    for count, colour in parts:
        width = 241 * count / total
        c.box(left, 156, width, 26, 0, fc=t[colour], ec="none")
        left += width
    for y, (count, colour), word in zip((128, 106, 84), parts, spec["legend5"], strict=True):
        c.box(x, y - 1, 11, 11, 2, fc=t[colour], ec="none")
        c.text(
            x + 20,
            y - 2,
            f"{num(count, spec['lang'])}  {word}",
            maxw=221,
            color=t["muted"],
            fontsize=11,
        )


def dark_lockup():
    """Derive ``lab-lockup-dark.png`` from the original: the black strokes take the dark ink."""
    from PIL import Image  # a dependency of matplotlib

    light = Image.open(HERE / "lab-lockup-light.png").convert("RGBA")
    ink = THEMES["dark"]["ink"]
    r, g, b = (int(ink[i : i + 2], 16) for i in (1, 3, 5))
    dark = Image.new("RGBA", light.size, (r, g, b, 0))
    dark.putalpha(light.getchannel("A"))
    dark.save(HERE / "lab-lockup-dark.png", optimize=True)


def load_figure_module():
    """Import the sealed ``scripts/make_figures.py`` without writing bytecode into its folder.

    Returns
    -------
    module
        The imported module, unchanged on disk.
    """
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(
        "make_figures", ROOT / "scripts" / "make_figures.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dark_figures(out):
    """Draw the four figures in every language on a dark page.

    The ink, grey and accent colours of the figure module are replaced before drawing, and the
    white marker fills become the page colour; nothing else changes, so every plotted value is
    the one of ``output/figures/``.

    Parameters
    ----------
    out : pathlib.Path
        Folder for ``<figure>-<lang>-dark.svg``.
    """
    from matplotlib.collections import PathCollection
    from matplotlib.colors import to_rgba
    from matplotlib.lines import Line2D

    t = THEMES["dark"]
    mf = load_figure_module()
    mf.INK, mf.GREY = t["ink"], t["muted"]
    mf.BLUE, mf.VERMILLION, mf.GREEN = t["blue"], t["vermillion"], t["green"]
    mf.apply_style()
    labels = mf.load_labels()
    out.mkdir(parents=True, exist_ok=True)
    white = to_rgba("white")
    for number, (reader, drawer) in mf.BUILDERS.items():
        data = reader()
        for lang, block in labels.items():
            fig = drawer(block, data)
            for line in fig.findobj(Line2D):
                if line.get_markerfacecolor() == "white":
                    line.set_markerfacecolor(t["bg"])
            for coll in fig.findobj(PathCollection):
                faces = coll.get_facecolor()
                if len(faces) and tuple(faces[0]) == white:
                    coll.set_facecolor(t["bg"])
            fig.savefig(
                out / f"{mf.FIG_STEMS[number]}-{lang}-dark.svg",
                format="svg",
                facecolor=t["bg"],
                transparent=False,
                metadata={"Date": None},
            )
            plt.close(fig)


def build_brand(out, languages=None, themes=None):
    """Draw the banners and findings cards.

    Parameters
    ----------
    out : pathlib.Path
        Destination folder.
    languages : iterable of str, optional
        Keys of ``LANGS``; all five by default.
    themes : iterable of str, optional
        ``light`` and ``dark`` by default.

    Returns
    -------
    list of pathlib.Path
        The files written.
    """
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "svg.fonttype": "path",
            "svg.hashsalt": "who-holds-the-lantern",
        }
    )
    data = facts()
    out.mkdir(parents=True, exist_ok=True)
    for lang in languages or LANGS:
        for theme in themes or THEMES:
            banner(lang, theme, out, data)
            findings(lang, theme, out, data)
    return sorted(out.glob("*.svg"))


if __name__ == "__main__":
    written = build_brand(HERE)
    dark_figures(FIGURES)
    dark_lockup()
    print(f"{len(written)} brand pictures -> {HERE}; 20 dark figures -> {FIGURES}")
