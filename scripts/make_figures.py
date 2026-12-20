# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Draw the four figures of the article from the frozen result files.

Summary
-------
Reads four frozen decision and result files and writes each figure as vector SVG and 300 dpi
PNG in five languages (pt-BR, en, es, it, he). No figure is drawn from anything else: no new
analysis, no re-run, no random draw that changes a plotted value.

Purpose
-------
Present registered results as figures with one claim each ("no figure without a claim"). All
visible text comes from ``scripts/figure_labels.json``, one block per language, so that another
language is added by writing one more block. Figures carry no title: the article puts the number
and the title above the figure. Quantities bounded by 1 (R, fractions) follow APA 7 on the axes:
no leading zero (".2" in en, ",2" in pt-BR, es, it); pt-BR, es and it use the decimal comma
everywhere. Hebrew (``he``) is drawn right to left: the text is shaped by the bidirectional
layout of matplotlib 3.11 or newer (libraqm), the numeric axes keep their left-to-right
direction, panel letters, legends and free annotations are mirrored, and the leading zero is
kept (``meta.leading_zero``) because a bare leading period would detach from its number in a
right-to-left line.

Claim map
---------
Each line: figure -> claim -> file and keys read -> assertion that locks the claim.

- ``fig1-prediction-vs-measurement`` -> the closed-form prediction of R holds in 94 of 96
  informative cells and 36 of 36 negative controls, and the two cells that do not confirm sit
  just outside the registered tolerance band -> ``output/study2b/decision.json``:
  ``informative_cells[*].{R_pred_AB, median_R_AB, R_pred_AAprime, median_R_AAprime, confirms}``,
  ``negative_control_cells[*].{same keys}`` -> the assertion named on the next line:
  ``tests/test_figures.py::test_fig1_claim_94_of_96_and_36_of_36``.
- ``fig2-who-decides`` -> (a) H3: in unstructured worlds seed disagreement at the faithful end is
  .578-.628; H4: it is lowest at the noise level of the largest operator gap, lower than at both
  ends of the grid; (b) H1: the band cross-modal cells match the operator prediction in 30 of 30
  -> ``output/study2c/decision.json``: ``cells[*].{cell, R_AAprime_c}``,
  ``hypotheses.H3.worlds[*].R_faithful``, ``hypotheses.H4.worlds[*].passes``,
  ``hypotheses.H1.cross_cells[*].{R_pred, R_c, confirms}``, and the noise level of the largest
  gap, ``worlds[*].sigma_star`` of ``data/study2c_predictions.json`` (frozen before training)
  -> ``tests/test_figures.py::test_fig2_claim_h3_h4_h1``.
- ``fig3-census`` -> at k = 32 the caption pairing identifies a subspace in each of three frozen
  encoders (split-half R about .04 against about .71 under permuted pairing), and the subspaces
  of different encoders differ (R .224-.437 against chance about .972) ->
  ``output/study7/results.json``:
  ``maps.<map>.split_half_R.<k>``, ``maps.<map>.split_half_R_null.<k>``,
  ``cross_map.<k>.R``, ``cross_map.<k>.chance_permuted_images``
  -> ``tests/test_figures.py::test_fig3_claim_identified_and_encoder_dependent``.
- ``fig4-readout`` -> reading the next-token model at [SEP] leaves D = 3.1333 points to the
  good-view JEPA, inconclusive under the registered 2.0-point band; G_s is above .25 in every
  seed; the mutual 10-NN audit replicates -> ``output/study4/decision.json``:
  ``runs[*].{arm, seed, primary_R@1, pooled_R@1, primary_mknn, pooled_mknn}``, ``D_points``,
  ``verdict_D``, ``G_s``, ``mknn_audit_replicates``
  -> ``tests/test_figures.py::test_fig4_claim_d_inconclusive_gs_and_mknn``.

Design choices
--------------
Figure 2 panel (a) plots the corrected median R between the A and A' streams of each cell
(``R_AAprime_c``) against sigma, one line per world; the largest operator gap is the sigma
named ``sigma_star`` in the frozen predictions file, which the decision file repeats for the
unstructured worlds only. The tolerance band of Figure 1 and of Figure 2(b) are the registered
rules (Study 2b: max(0.003, 0.05 x prediction); Study 2c: max(0.05, 0.1 x prediction)). Values
that are zero or negative cannot sit on a logarithmic axis; they are drawn at the axis edge
and the figure says so. Figure 4 adds the pooled read-out to the mutual 10-NN panel because
the audited claim compares the lead over [SEP] with the lead over pooling. Text is drawn as
paths (``svg.fonttype = "path"``) with the DejaVu Sans font bundled with matplotlib, so the
files do not depend on the fonts of the machine.

Inputs
------
``output/study2b/decision.json``, ``output/study2c/decision.json``,
``data/study2c_predictions.json``, ``output/study7/results.json``,
``output/study4/decision.json`` and ``scripts/figure_labels.json``. Nothing else is read.

Outputs
-------
``output/figures/fig{N}-{slug}-{lang}.svg`` and ``.png`` for N in 1-4 and lang in pt-BR, en,
es, it, he: 40 files. The SVG is byte-reproducible (fixed hash salt, no date).

How to run
----------
``uv run --project . --python 3.12 --with matplotlib python scripts/make_figures.py``
(matplotlib 3.11 or newer is not a dependency of the package; ``--with`` adds it for the run
only; Hebrew needs the bidirectional layout of that version). Options:
``--out-dir`` (default ``output/figures``) and ``--dpi`` (default 300).

Status
------
Post hoc presentation of registered results; not a study and not registered.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import ft2font  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("pt-BR", "en", "es", "it", "he")
RLM = "\u200f"  # right-to-left mark: makes a line that starts with Latin letters read right to left
FONT_SIZE = 9

# Okabe-Ito palette (colour-blind safe).
BLUE = "#0072B2"
VERMILLION = "#D55E00"
GREEN = "#009E73"
ORANGE = "#E69F00"
SKY = "#56B4E9"
PURPLE = "#CC79A7"
GREY = "#6B6B6B"
INK = "#1A1A1A"

FIG_STEMS = {
    1: "fig1-prediction-vs-measurement",
    2: "fig2-who-decides",
    3: "fig3-census",
    4: "fig4-readout",
}
LOG_FLOOR = 1e-5
STUDY2B_TOL = (0.003, 0.05)
STUDY2C_TOL = (0.05, 0.1)
STUDY4_BAND_POINTS = 2.0
MAPS = ("tfidf_svd", "bert_mean", "jepa_cls")
MAP_LABEL_KEYS = {"tfidf_svd": "tfidf", "bert_mean": "bert", "jepa_cls": "jepa"}


def apply_style() -> None:
    """Set the matplotlib parameters shared by every figure.

    Notes
    -----
    One font size (9 pt) for every text element, text as paths, a fixed SVG hash salt and a
    transparent background make the files reproducible and independent of the machine.
    """
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": FONT_SIZE,
            "axes.labelsize": FONT_SIZE,
            "axes.titlesize": FONT_SIZE,
            "xtick.labelsize": FONT_SIZE,
            "ytick.labelsize": FONT_SIZE,
            "legend.fontsize": FONT_SIZE,
            "figure.facecolor": "none",
            "axes.facecolor": "none",
            "savefig.facecolor": "none",
            "savefig.transparent": True,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8,
            "svg.fonttype": "path",
            "svg.hashsalt": "who-holds-the-lantern",
            "mathtext.fontset": "dejavusans",
            "legend.frameon": False,
            "lines.solid_capstyle": "butt",
        }
    )


def load_json(rel: str) -> dict | list:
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
    with (ROOT / rel).open(encoding="utf-8") as handle:
        return json.load(handle)


def load_labels(path: Path | None = None) -> dict:
    """Read the label file and prepare the right-to-left blocks.

    Parameters
    ----------
    path : pathlib.Path, optional
        Label file; defaults to ``scripts/figure_labels.json``.

    Returns
    -------
    dict
        Language code -> label block, without the ``_readme`` entry. In a block whose
        ``meta.direction`` is ``rtl`` every line of every string starts with a right-to-left
        mark (placeholders in braces are untouched, they are filled before drawing).

    Raises
    ------
    RuntimeError
        If a language is right to left and this matplotlib has no bidirectional text layout
        (libraqm, shipped with matplotlib 3.11 and newer).
    """
    path = path or ROOT / "scripts" / "figure_labels.json"
    with path.open(encoding="utf-8") as handle:
        labels = json.load(handle)
    labels.pop("_readme", None)
    for lang, block in labels.items():
        if block["meta"]["direction"] == "rtl":
            if not hasattr(ft2font, "__libraqm_version__"):
                raise RuntimeError(f"{lang}: right-to-left text needs matplotlib 3.11 or newer")
            labels[lang] = _prefix_rtl(block)
    return labels


def _prefix_rtl(node: dict | str | list) -> dict | str | list:
    """Start every line of every string with a right-to-left mark (``meta`` is left alone).

    Parameters
    ----------
    node : dict, str or list
        A label block, or a part of one.

    Returns
    -------
    dict, str or list
        The same structure with the mark added to each line of each string.
    """
    if isinstance(node, dict):
        return {k: v if k == "meta" else _prefix_rtl(v) for k, v in node.items()}
    if isinstance(node, str):
        return "\n".join(RLM + line for line in node.split("\n"))
    return node


def is_rtl(meta: dict) -> bool:
    """Tell whether a language is written right to left.

    Parameters
    ----------
    meta : dict
        The ``meta`` block of a language.

    Returns
    -------
    bool
        True when ``meta.direction`` is ``rtl``.
    """
    return meta["direction"] == "rtl"


def lines_right(meta: dict) -> dict:
    """Return the keyword that right-aligns the lines of a multi-line text (right to left).

    Parameters
    ----------
    meta : dict
        The ``meta`` block of a language.

    Returns
    -------
    dict
        ``{"multialignment": "right"}`` for a right-to-left language, else an empty dict.
    """
    return {"multialignment": "right"} if is_rtl(meta) else {}


def side(meta: dict, x: float, ha: str) -> tuple[float, str]:
    """Mirror a free annotation across the vertical axis of an axes for right-to-left text.

    Parameters
    ----------
    meta : dict
        The ``meta`` block of a language.
    x : float
        Anchor in axes coordinates.
    ha : {"left", "right"}
        Horizontal alignment in the left-to-right layout.

    Returns
    -------
    tuple of (float, str)
        Anchor and alignment to draw with; unchanged for left-to-right languages.
    """
    if not is_rtl(meta):
        return x, ha
    return 1 - x, {"left": "right", "right": "left"}[ha]


def fmt(x: float, meta: dict, decimals: int | None = None, bounded: bool = False) -> str:
    """Format a number with the decimal mark of the language.

    Parameters
    ----------
    x : float
        Value to print.
    meta : dict
        The ``meta`` block of a language (key ``decimal``).
    decimals : int, optional
        Digits after the mark; when omitted the shortest ``%g`` form is used.
    bounded : bool, default False
        Drop the leading zero (APA 7, quantities that cannot exceed 1), unless the language
        sets ``meta.leading_zero`` (Hebrew).

    Returns
    -------
    str
        The formatted number.
    """
    text = f"{x:.{decimals}f}" if decimals is not None else f"{x:g}"
    if bounded and not meta.get("leading_zero", False):
        if text.startswith("0."):
            text = text[1:]
        elif text.startswith("-0."):
            text = "-" + text[2:]
    return text.replace(".", meta["decimal"])


def bounded_formatter(meta: dict, decimals: int | None = 1) -> FuncFormatter:
    """Return a tick formatter for quantities bounded by 1.

    Parameters
    ----------
    meta : dict
        The ``meta`` block of a language.
    decimals : int, optional
        Digits after the mark; ``None`` for the shortest form.

    Returns
    -------
    matplotlib.ticker.FuncFormatter
        Formatter with no leading zero; zero and one print without decimals.
    """

    def _fmt(value: float, _pos: int) -> str:
        """Format one tick value."""
        if value in (0, 1):
            return str(int(value))
        return fmt(value, meta, decimals, bounded=True)

    return FuncFormatter(_fmt)


def plain_formatter(meta: dict) -> FuncFormatter:
    """Return a tick formatter for unbounded quantities with the language's decimal mark.

    Parameters
    ----------
    meta : dict
        The ``meta`` block of a language.

    Returns
    -------
    matplotlib.ticker.FuncFormatter
        Formatter using the shortest form of the number.
    """
    return FuncFormatter(lambda value, _pos: fmt(value, meta))


def power_ticks(ax: plt.Axes, axis: str, exponents: list[int]) -> None:
    """Label a logarithmic axis with powers of ten (language neutral).

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes to modify.
    axis : {"x", "y"}
        Axis to label.
    exponents : list of int
        Exponents of the ticks.
    """
    ticks = [10.0**e for e in exponents]
    labels = [f"$10^{{{e}}}$" for e in exponents]
    target = ax.xaxis if axis == "x" else ax.yaxis
    target.set_major_locator(FixedLocator(ticks))
    target.set_minor_locator(NullLocator())
    (ax.set_xticklabels if axis == "x" else ax.set_yticklabels)(labels)


def panel_letter(ax: plt.Axes, letter: str, meta: dict) -> None:
    """Write a bold panel letter at the top corner of an axes (top right for right to left).

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes to annotate.
    letter : str
        Latin letter without parentheses (a, b or c); ``meta.panels`` replaces it when present.
    meta : dict
        The ``meta`` block of a language.
    """
    if "panels" in meta:
        letter = meta["panels"]["abc".index(letter)]
    x, ha = side(meta, -0.02, "left")
    text = f"({letter})"
    ax.text(
        x, 1.04, RLM + text if is_rtl(meta) else text, transform=ax.transAxes, weight="bold", ha=ha
    )


def tolerance(pred: np.ndarray, floor: float, rel: float) -> np.ndarray:
    """Return the registered tolerance ``max(floor, rel * prediction)``.

    Parameters
    ----------
    pred : numpy.ndarray
        Predicted values.
    floor : float
        Absolute part of the tolerance.
    rel : float
        Relative part of the tolerance.

    Returns
    -------
    numpy.ndarray
        Tolerance at each prediction.
    """
    return np.maximum(floor, rel * np.asarray(pred))


def save_figure(fig: plt.Figure, out_dir: Path, stem: str, lang: str, dpi: int) -> list[Path]:
    """Write one figure as SVG and PNG without dates or machine metadata.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        Figure to write.
    out_dir : pathlib.Path
        Destination folder, created if missing.
    stem : str
        File name stem, for example ``fig1-prediction-vs-measurement``.
    lang : str
        Language code appended to the stem.
    dpi : int
        Resolution of the PNG.

    Returns
    -------
    list of pathlib.Path
        The two files written.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext, meta in (("svg", {"Date": None}), ("png", {"Software": None})):
        path = out_dir / f"{stem}-{lang}.{ext}"
        fig.savefig(path, format=ext, dpi=dpi, transparent=True, metadata=meta)
        paths.append(path)
    plt.close(fig)
    return paths


def _clip(values: np.ndarray, floor: float = LOG_FLOOR) -> np.ndarray:
    """Raise values below ``floor`` to ``floor`` so they can sit on a logarithmic axis.

    Parameters
    ----------
    values : numpy.ndarray
        Values to clip.
    floor : float
        Lowest value drawn.

    Returns
    -------
    numpy.ndarray
        Clipped copy.
    """
    return np.maximum(np.asarray(values, dtype=float), floor)


# ----------------------------------------------------------------------------------------------
# Figure 1: Study 2b, prediction against measurement
# ----------------------------------------------------------------------------------------------


def read_fig1() -> dict:
    """Read the points of Figure 1 from ``output/study2b/decision.json``.

    Returns
    -------
    dict
        Arrays ``inf_ab``, ``inf_aa`` and ``controls`` of (prediction, measurement) pairs, the
        list ``fail`` of comparisons outside the registered tolerance in non-confirming cells,
        and the counts of confirming cells.
    """
    decision = load_json("output/study2b/decision.json")
    inf = decision["informative_cells"]
    ctl = decision["negative_control_cells"]
    floor, rel = STUDY2B_TOL
    ab = np.array([[c["R_pred_AB"], c["median_R_AB"]] for c in inf])
    aa = np.array([[c["R_pred_AAprime"], c["median_R_AAprime"]] for c in inf])
    controls = np.array(
        [
            [c[p], c[m]]
            for c in ctl
            for p, m in (("R_pred_AB", "median_R_AB"), ("R_pred_AAprime", "median_R_AAprime"))
        ]
    )
    fail = []
    for cell in inf:
        if cell["confirms"]:
            continue
        for p, m in (("R_pred_AB", "median_R_AB"), ("R_pred_AAprime", "median_R_AAprime")):
            if abs(cell[m] - cell[p]) > float(tolerance(cell[p], floor, rel)):
                fail.append((cell[p], cell[m]))
    return {
        "ab": ab,
        "aa": aa,
        "controls": controls,
        "fail": fail,
        "k": sum(c["confirms"] for c in inf),
        "n": len(inf),
        "kc": sum(c["confirms"] for c in ctl),
        "nc": len(ctl),
    }


def draw_fig1(labels: dict, data: dict) -> plt.Figure:
    """Draw Figure 1: predicted against measured R, log-log, with the tolerance band.

    Parameters
    ----------
    labels : dict
        Label block of one language.
    data : dict
        Output of :func:`read_fig1`.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, not yet saved.
    """
    meta, lab = labels["meta"], labels["fig1"]
    fig, ax = plt.subplots(figsize=(5.4, 5.2), layout="constrained")
    lo, hi = 7e-6, 1.4
    grid = np.logspace(np.log10(lo), np.log10(hi), 400)
    tol = tolerance(grid, *STUDY2B_TOL)
    ax.fill_between(
        grid,
        np.maximum(grid - tol, 1e-9),
        grid + tol,
        color=SKY,
        alpha=0.3,
        linewidth=0,
        label=lab["band"],
    )
    ax.plot([lo, hi], [lo, hi], color=INK, linewidth=0.8, label=lab["identity"])
    ctl = data["controls"]
    ax.scatter(
        _clip(ctl[:, 0]),
        _clip(ctl[:, 1]),
        s=14,
        marker="s",
        facecolors="none",
        edgecolors=GREY,
        linewidths=0.7,
        label=lab["controls"],
    )
    ax.scatter(
        _clip(data["ab"][:, 0]),
        _clip(data["ab"][:, 1]),
        s=16,
        color=BLUE,
        alpha=0.85,
        linewidths=0,
        label=lab["inf_ab"],
    )
    ax.scatter(
        _clip(data["aa"][:, 0]),
        _clip(data["aa"][:, 1]),
        s=18,
        marker="^",
        color=GREEN,
        alpha=0.85,
        linewidths=0,
        label=lab["inf_aa"],
    )
    fx = [p for p, _ in data["fail"]]
    fy = [m for _, m in data["fail"]]
    ax.scatter(
        fx,
        fy,
        s=120,
        facecolors="none",
        edgecolors=VERMILLION,
        linewidths=1.6,
        label=f"{lab['fail']} ({len(data['fail'])})",
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    power_ticks(ax, "x", [-5, -4, -3, -2, -1, 0])
    power_ticks(ax, "y", [-5, -4, -3, -2, -1, 0])
    ax.set_xlabel(lab["xlabel"])
    ax.set_ylabel(lab["ylabel"])
    ax.legend(loc="upper left", handletextpad=0.4, borderaxespad=0.2, markerfirst=not is_rtl(meta))
    ax.text(
        0.98,
        0.17,
        lab["annot"].format(k=data["k"], n=data["n"], kc=data["kc"], nc=data["nc"]),
        transform=ax.transAxes,
        ha="right",
        va="bottom",
    )
    floor_txt = "10\u207b\u2075" if is_rtl(meta) else "$10^{-5}$"  # no mathtext inside bidi text
    ax.text(
        0.98,
        0.03,
        lab["clip"].format(floor=floor_txt),
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        color=GREY,
    )
    return fig


# ----------------------------------------------------------------------------------------------
# Figure 2: Study 2c, who decides
# ----------------------------------------------------------------------------------------------


def read_fig2() -> dict:
    """Read the series of Figure 2 from ``output/study2c/decision.json``.

    Returns
    -------
    dict
        ``worlds``: list of dicts with family, world seed, sigma values, R values and the sigma
        of the largest operator gap; ``cross``: list of (B stream, prediction, measurement);
        ``faithful``: (min, max) of R at the faithful end of the unstructured worlds;
        ``k`` and ``n``: confirming and total band cross-modal cells.
    """
    decision = load_json("output/study2c/decision.json")
    predictions = load_json("data/study2c_predictions.json")
    star = {w["world_seed"]: w["sigma_star"] for w in predictions["worlds"]}
    series: dict[tuple[str, int], list[tuple[float, float]]] = {}
    for cell in decision["cells"]:
        family, world, sigma = cell["cell"]
        series.setdefault((family, world), []).append((sigma, cell["R_AAprime_c"]))
    worlds = []
    for (family, world), points in sorted(series.items()):
        points.sort()
        worlds.append(
            {
                "family": family,
                "world": world,
                "sigma": np.array([p[0] for p in points]),
                "R": np.array([p[1] for p in points]),
                "star": star[world],
            }
        )
    cross_cells = decision["hypotheses"]["H1"]["cross_cells"]
    faithful = [w["R_faithful"] for w in decision["hypotheses"]["H3"]["worlds"]]
    return {
        "worlds": worlds,
        "cross": [(c["B"], c["R_pred"], c["R_c"]) for c in cross_cells],
        "faithful": (min(faithful), max(faithful)),
        "k": sum(c["confirms"] for c in cross_cells),
        "n": len(cross_cells),
    }


def draw_fig2(labels: dict, data: dict) -> plt.Figure:
    """Draw Figure 2: seed disagreement against noise, and cross-modal prediction.

    Parameters
    ----------
    labels : dict
        Label block of one language.
    data : dict
        Output of :func:`read_fig2`.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, not yet saved.
    """
    meta, lab = labels["meta"], labels["fig2"]
    fig, panels = plt.subplots(1, 2, figsize=(9.4, 4.0), layout="constrained")
    ax, bx = panels[::-1] if is_rtl(meta) else panels  # right to left: panel (a) on the right
    colours = {"smooth": BLUE, "unstructured": VERMILLION}
    for world in data["worlds"]:
        colour = colours[world["family"]]
        ax.plot(
            world["sigma"],
            world["R"],
            color=colour,
            linewidth=1.3,
            marker="o",
            markersize=3.2,
            alpha=0.9,
        )
        i = int(np.argmin(np.abs(world["sigma"] - world["star"])))
        ax.scatter(
            [world["sigma"][i]],
            [world["R"][i]],
            s=60,
            marker="D",
            facecolors="white",
            edgecolors=INK,
            linewidths=1.1,
            zorder=5,
        )
    ax.set_xscale("log")
    sigmas = [0.5, 1, 2, 4, 6, 10, 16]
    ax.xaxis.set_major_locator(FixedLocator(sigmas))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(plain_formatter(meta))
    ax.set_ylim(-0.02, 0.8)
    ax.yaxis.set_major_formatter(bounded_formatter(meta))
    ax.set_xlabel(lab["xlabel_a"])
    ax.set_ylabel(lab["ylabel_a"])
    handles = [
        Line2D([], [], color=BLUE, marker="o", markersize=3.2, label=lab["smooth"]),
        Line2D([], [], color=VERMILLION, marker="o", markersize=3.2, label=lab["unstructured"]),
        Line2D(
            [],
            [],
            color="none",
            marker="D",
            markerfacecolor="white",
            markeredgecolor=INK,
            label=lab["star"],
        ),
    ]
    ax.legend(
        handles=handles,
        loc="upper left" if is_rtl(meta) else "upper right",
        handletextpad=0.4,
        markerfirst=not is_rtl(meta),
    )
    lo, hi = data["faithful"]
    fx, fha = side(meta, 0.03, "left")
    ax.text(
        fx,
        0.97,
        lab["faithful"].format(lo=fmt(lo, meta, 2, True), hi=fmt(hi, meta, 2, True)),
        transform=ax.transAxes,
        ha=fha,
        va="top",
        color=VERMILLION,
    )
    panel_letter(ax, "a", meta)

    styles = {
        "B0": (BLUE, "o", lab["b0"]),
        "B45": (GREEN, "^", lab["b45"]),
        "B90": (PURPLE, "s", lab["b90"]),
        "B": (VERMILLION, "D", lab["bu"]),
    }
    lo_b, hi_b = 2.5e-3, 1.5
    grid = np.logspace(np.log10(lo_b), np.log10(hi_b), 300)
    tol = tolerance(grid, *STUDY2C_TOL)
    bx.fill_between(
        grid,
        np.maximum(grid - tol, 1e-9),
        grid + tol,
        color=SKY,
        alpha=0.3,
        linewidth=0,
        label=lab["band"],
    )
    bx.plot([lo_b, hi_b], [lo_b, hi_b], color=INK, linewidth=0.8, label=lab["identity"])
    for key, (colour, marker, name) in styles.items():
        pts = np.array([[p, m] for b, p, m in data["cross"] if b == key])
        if len(pts):
            bx.scatter(
                pts[:, 0],
                pts[:, 1],
                s=26,
                marker=marker,
                color=colour,
                alpha=0.85,
                linewidths=0,
                label=name,
            )
    bx.set_xscale("log")
    bx.set_yscale("log")
    bx.set_xlim(lo_b, hi_b)
    bx.set_ylim(lo_b, hi_b)
    bx.set_aspect("equal")
    power_ticks(bx, "x", [-2, -1, 0])
    power_ticks(bx, "y", [-2, -1, 0])
    bx.set_xlabel(lab["xlabel_b"])
    bx.set_ylabel(lab["ylabel_b"])
    bx.legend(loc="lower right", handletextpad=0.4, markerfirst=not is_rtl(meta))
    bx.text(
        0.03,
        0.97,
        lab["annot"].format(k=data["k"], n=data["n"]),
        transform=bx.transAxes,
        ha="left",
        va="top",
        **lines_right(meta),
    )
    panel_letter(bx, "b", meta)
    return fig


# ----------------------------------------------------------------------------------------------
# Figure 3: Study 7, census
# ----------------------------------------------------------------------------------------------


def read_fig3() -> dict:
    """Read the series of Figure 3 from ``output/study7/results.json``.

    Returns
    -------
    dict
        ``split`` and ``null``: map -> k -> list of 20 R values; ``cross``: k -> list of
        (pair key, measured R, chance reference); the chance reference of a pair is the mean of
        the chance values of its two maps (they differ by less than .001).
    """
    results = load_json("output/study7/results.json")
    split = {m: {k: results["maps"][m]["split_half_R"][k] for k in ("32", "128")} for m in MAPS}
    null = {m: {k: results["maps"][m]["split_half_R_null"][k] for k in ("32", "128")} for m in MAPS}
    cross: dict[str, list[tuple[str, float, float]]] = {}
    for k in ("32", "128"):
        block = results["cross_map"][k]
        rows = []
        for a, b in (
            ("tfidf_svd", "bert_mean"),
            ("tfidf_svd", "jepa_cls"),
            ("bert_mean", "jepa_cls"),
        ):
            chance = (block["chance_permuted_images"][a] + block["chance_permuted_images"][b]) / 2
            rows.append((f"{MAP_LABEL_KEYS[a]}|{MAP_LABEL_KEYS[b]}", block["R"][a][b], chance))
        cross[k] = rows
    return {"split": split, "null": null, "cross": cross}


def _strip(
    ax: plt.Axes, x: float, values: list[float], colour: str, marker: str, rng: np.random.Generator
) -> None:
    """Draw one dot strip and its median bar.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes to draw on.
    x : float
        Horizontal centre of the strip.
    values : list of float
        Values to draw as dots.
    colour : str
        Dot colour.
    marker : str
        Dot marker.
    rng : numpy.random.Generator
        Seeded generator for the horizontal jitter (the jitter never changes a plotted value).
    """
    jitter = rng.uniform(-0.09, 0.09, len(values))
    ax.scatter(x + jitter, values, s=14, color=colour, marker=marker, alpha=0.8, linewidths=0)
    med = float(np.median(values))
    ax.plot([x - 0.17, x + 0.17], [med, med], color=INK, linewidth=1.6, solid_capstyle="butt")


def draw_fig3(labels: dict, data: dict) -> plt.Figure:
    """Draw Figure 3: split-half strips at k = 32 and 128, and the cross-map comparison.

    Parameters
    ----------
    labels : dict
        Label block of one language.
    data : dict
        Output of :func:`read_fig3`.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, not yet saved.
    """
    meta, lab = labels["meta"], labels["fig3"]
    fig = plt.figure(figsize=(11.0, 4.1), layout="constrained")
    rtl = is_rtl(meta)  # right to left: panel (a) on the right, so the columns are reversed
    grid = fig.add_gridspec(1, 3, width_ratios=[1.35, 1, 1] if rtl else [1, 1, 1.35])
    ax1 = fig.add_subplot(grid[2 if rtl else 0])
    ax2 = fig.add_subplot(grid[1], sharey=ax1)
    cx = fig.add_subplot(grid[0 if rtl else 2])
    rng = np.random.default_rng(0)
    for ax, k, letter in ((ax1, "32", "a"), (ax2, "128", "b")):
        for i, m in enumerate(MAPS):
            _strip(ax, i - 0.22, data["split"][m][k], BLUE, "o", rng)
            _strip(ax, i + 0.22, data["null"][m][k], VERMILLION, "s", rng)
        ax.set_xticks(range(3))
        ax.set_xticklabels([labels["maps"][MAP_LABEL_KEYS[m]] for m in MAPS])
        ax.set_xlim(-0.65, 2.65)
        ax.set_ylim(0, 1)
        ax.yaxis.set_major_formatter(bounded_formatter(meta))
        kx, kha = side(meta, 0.03, "left")
        ax.text(
            kx,
            0.97,
            lab["k_label"].format(k=k),
            transform=ax.transAxes,
            ha=kha,
            va="top",
            weight="bold",
        )
        panel_letter(ax, letter, meta)
    ax1.set_ylabel(lab["ylabel"])
    plt.setp(ax2.get_yticklabels(), visible=False)
    handles = [
        Line2D(
            [], [], color=BLUE, marker="o", linestyle="none", markersize=4.5, label=lab["split"]
        ),
        Line2D(
            [],
            [],
            color=VERMILLION,
            marker="s",
            linestyle="none",
            markersize=4.5,
            label=lab["null"],
        ),
        Line2D([], [], color=INK, linewidth=1.6, label=lab["median"]),
    ]
    ax2.legend(
        handles=handles,
        loc="upper left" if is_rtl(meta) else "upper right",
        handletextpad=0.4,
        borderaxespad=0.2,
        markerfirst=not is_rtl(meta),
    )

    rows = []
    for k in ("32", "128"):
        for pair, value, chance in data["cross"][k]:
            rows.append((k, pair, value, chance))
    ypos = [0, 1, 2, 3.8, 4.8, 5.8]
    for y, (_k, _pair, value, chance) in zip(ypos, rows, strict=True):
        cx.plot([value, chance], [y, y], color=GREY, linewidth=0.8, zorder=1)
        cx.scatter([value], [y], s=40, color=BLUE, zorder=3, linewidths=0)
        cx.scatter(
            [chance], [y], s=40, facecolors="white", edgecolors=VERMILLION, linewidths=1.3, zorder=3
        )
        cx.text(value, y + 0.32, fmt(value, meta, 3, True), ha="center", va="bottom")
    cx.set_yticks(ypos)
    cx.set_yticklabels([f"{labels['pairs'][pair]}, k = {k}" for k, pair, _, _ in rows])
    cx.invert_yaxis()
    cx.set_xlim(0, 1.08)
    cx.xaxis.set_major_formatter(bounded_formatter(meta))
    cx.set_xlabel(lab["xlabel_c"])
    handles = [
        Line2D(
            [], [], color=BLUE, marker="o", linestyle="none", markersize=6, label=lab["measured"]
        ),
        Line2D(
            [],
            [],
            color=VERMILLION,
            marker="o",
            linestyle="none",
            markerfacecolor="white",
            markersize=6,
            label=lab["chance"],
        ),
    ]
    cx.legend(
        handles=handles,
        loc="center left",
        bbox_to_anchor=(0.0, 0.5),
        handletextpad=0.4,
        markerfirst=not is_rtl(meta),
    )
    panel_letter(cx, "c", meta)
    return fig


# ----------------------------------------------------------------------------------------------
# Figure 4: Study 4, read-out replication
# ----------------------------------------------------------------------------------------------


def read_fig4() -> dict:
    """Read the series of Figure 4 from ``output/study4/decision.json``.

    Returns
    -------
    dict
        ``r1``: arm -> list of R@1 values in percentage points (seed order); ``mknn``: arm ->
        list of mutual 10-NN values; ``D``: the registered D in points; ``band``: the
        registered band in points. Arms are ``jepa``, ``sep`` (next-token read at [SEP]) and
        ``pooled`` (next-token pooled read-out).
    """
    decision = load_json("output/study4/decision.json")
    runs = sorted(decision["runs"], key=lambda r: (r["arm"], r["seed"]))
    jepa = [r for r in runs if r["arm"] == "jepa"]
    ntp = [r for r in runs if r["arm"] == "ntp"]
    return {
        "r1": {
            "jepa": [100 * r["primary_R@1"] for r in jepa],
            "sep": [100 * r["primary_R@1"] for r in ntp],
            "pooled": [100 * r["pooled_R@1"] for r in ntp],
        },
        "mknn": {
            "jepa": [r["primary_mknn"] for r in jepa],
            "sep": [r["primary_mknn"] for r in ntp],
            "pooled": [r["pooled_mknn"] for r in ntp],
        },
        "D": decision["D_points"],
        "band": STUDY4_BAND_POINTS,
    }


def draw_fig4(labels: dict, data: dict) -> plt.Figure:
    """Draw Figure 4: R@1 per seed with the D bracket, and mutual 10-NN per seed.

    Parameters
    ----------
    labels : dict
        Label block of one language.
    data : dict
        Output of :func:`read_fig4`.

    Returns
    -------
    matplotlib.figure.Figure
        The figure, not yet saved.
    """
    meta, lab = labels["meta"], labels["fig4"]
    fig, panels = plt.subplots(1, 2, figsize=(8.6, 4.1), layout="constrained")
    ax, bx = panels[::-1] if is_rtl(meta) else panels  # right to left: panel (a) on the right
    arms = ("jepa", "sep", "pooled")
    colours = {"jepa": BLUE, "sep": VERMILLION, "pooled": GREEN}
    markers = ("o", "s", "^")
    names = [lab[a] for a in arms]
    offsets = (-0.12, 0.0, 0.12)
    for panel, key in ((ax, "r1"), (bx, "mknn")):
        for i, arm in enumerate(arms):
            vals = data[key][arm]
            for off, v, mk in zip(offsets, vals, markers, strict=True):
                panel.scatter(
                    [i + off],
                    [v],
                    s=34,
                    color=colours[arm],
                    marker=mk,
                    linewidths=0,
                    alpha=0.9,
                    zorder=3,
                )
            mean = float(np.mean(vals))
            panel.plot([i - 0.25, i + 0.25], [mean, mean], color=INK, linewidth=1.6, zorder=4)
        panel.set_xticks(range(3))
        panel.set_xticklabels(names)
        panel.set_xlim(-0.55, 2.55)
    means = {a: float(np.mean(data["r1"][a])) for a in arms}
    top, sep = means["jepa"], means["sep"]
    ax.axhspan(top - data["band"], top, xmin=0.02, xmax=0.62, color=SKY, alpha=0.3, linewidth=0)
    ax.text(
        0.5,
        top - data["band"] / 2,
        lab["band"].format(band=fmt(data["band"], meta, 1)),
        ha="left",
        va="center",
        color=BLUE,
        **lines_right(meta),
    )
    ax.plot([0.25, 1.5], [top, top], color=GREY, linewidth=0.7, linestyle=(0, (3, 2)))
    ax.plot([1.25, 1.5], [sep, sep], color=GREY, linewidth=0.7, linestyle=(0, (3, 2)))
    ax.annotate(
        "",
        xy=(1.5, top),
        xytext=(1.5, sep),
        arrowprops={
            "arrowstyle": "<->",
            "color": INK,
            "linewidth": 1.0,
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )
    ax.text(
        1.56,
        (top + sep) / 2,
        lab["d_label"].format(d=fmt(data["D"], meta, 2)),
        ha="left",
        va="center",
        weight="bold",
    )
    ax.set_ylim(11, 27.5)
    ax.yaxis.set_major_formatter(plain_formatter(meta))
    ax.set_ylabel(lab["ylabel_a"])
    bx.set_ylim(0.1, 0.26)
    bx.yaxis.set_major_formatter(bounded_formatter(meta, 2))
    bx.set_ylabel(lab["ylabel_b"])
    handles = [
        *[
            Line2D(
                [],
                [],
                color=GREY,
                marker=mk,
                linestyle="none",
                markersize=5,
                label=lab["seed"].format(i=i),
            )
            for i, mk in enumerate(markers)
        ],
        Line2D([], [], color=INK, linewidth=1.6, label=lab["mean"]),
    ]
    bx.legend(handles=handles, loc="upper right", handletextpad=0.4, markerfirst=not is_rtl(meta))
    panel_letter(ax, "a", meta)
    panel_letter(bx, "b", meta)
    return fig


# ----------------------------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------------------------

BUILDERS = {
    1: (read_fig1, draw_fig1),
    2: (read_fig2, draw_fig2),
    3: (read_fig3, draw_fig3),
    4: (read_fig4, draw_fig4),
}


def build_all(out_dir: Path, dpi: int = 300, labels_path: Path | None = None) -> list[Path]:
    """Build every figure in every language of the label file.

    Parameters
    ----------
    out_dir : pathlib.Path
        Destination folder.
    dpi : int, default 300
        Resolution of the PNG files.
    labels_path : pathlib.Path, optional
        Label file; defaults to ``scripts/figure_labels.json``.

    Returns
    -------
    list of pathlib.Path
        Every file written (SVG and PNG per figure and language).
    """
    apply_style()
    labels = load_labels(labels_path)
    written: list[Path] = []
    for number, (reader, drawer) in BUILDERS.items():
        data = reader()
        for lang, block in labels.items():
            fig = drawer(block, data)
            written += save_figure(fig, out_dir, FIG_STEMS[number], lang, dpi)
    return written


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        0 on success.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=ROOT / "output" / "figures")
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args(argv)
    files = build_all(args.out_dir, args.dpi)
    print(f"wrote {len(files)} files to {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
