# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Contrasts of views and texts in Table 7 of the evaluated paper (post hoc arithmetic).

Summary
-------
Table 7 of Balestriero and LeCun (arXiv:2610.39302, appendix, printed page 25) trains text
JEPAs that differ only in the texts of each image or only in the views. Differences between rows
that share everything but one factor separate the effect of the views from the effect of the
texts. This script computes every such difference exactly from the printed values.

Purpose
-------
Post hoc analysis (not part of any registered study). It quantifies how much of the reported
alignment comes from which texts describe the images (who writes the descriptions) and how much
from the choice of positive pairs (good or bad views), on both reported scores.

Contrasts
---------
- Views at fixed texts and scale (good minus bad): ``V1`` alt-text and two LLaVA recaptions,
  50M images; ``V2`` two LLaVA recaptions, 50M images.
- Texts at fixed (bad) views and scale: ``T1`` two LLaVA recaptions minus alt-text, 50M images;
  ``T2`` alt-text and two LLaVA recaptions minus alt-text, 50M images.
- ``N1`` (confounded, reported for completeness): alt-text with a text-only paraphrase and good
  views minus alt-text with bad views, 2.24M images; views and the added paraphrase change
  together. This is the only contrast without an image captioner.

For every contrast the seed ranges of the two rows are compared: ``separated`` is true when the
lowest seed of the higher row lies above the highest seed of the lower row.

Inputs
------
``data/paper_table7.json`` (values exactly as printed).

Outputs
-------
``output/table7_contrasts.json`` and a table on standard output.

How to run
----------
``uv run --project . --python 3.12 python scripts/table7_contrasts.py``

Status
------
Post hoc, written after the registered studies were designed; it changes no registered result.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "paper_table7.json"
OUT = ROOT / "output" / "table7_contrasts.json"
SCORES = ("wit", "flickr_r1")

# name -> (higher row, lower row, factor that changes, note)
CONTRASTS = {
    "V1": ("50M-recap3-good", "50M-recap3-bad", "views", "alt-text and two LLaVA recaptions"),
    "V2": ("50M-llava2-good", "50M-llava2-bad", "views", "two LLaVA recaptions"),
    "T1": ("50M-llava2-bad", "50M-alt-bad", "texts", "two LLaVA recaptions vs alt-text"),
    "T2": ("50M-recap3-bad", "50M-alt-bad", "texts", "alt-text and LLaVA vs alt-text"),
    "N1": ("2M-alt-para-good", "2M-alt-bad", "confounded", "paraphrase and good views"),
}


def load_rows(path: Path = DATA) -> dict[str, dict]:
    """Load the transcribed rows keyed by id.

    Parameters
    ----------
    path : pathlib.Path, optional
        Transcription file.

    Returns
    -------
    dict of str to dict
        Row id to row, with every score as a list of ``Decimal`` (mean, low, high).
    """
    rows = json.loads(path.read_text())["rows"]
    return {r["id"]: {**r, **{s: [Decimal(v) for v in r[s]] for s in SCORES}} for r in rows}


def contrast(rows: dict[str, dict], high: str, low: str) -> dict[str, dict]:
    """Return the difference of two rows on each score, with the seed-range separation.

    Parameters
    ----------
    rows : dict
        Output of :func:`load_rows`.
    high, low : str
        Row ids (``high`` minus ``low``).

    Returns
    -------
    dict
        Per score: ``difference`` (exact, as text) and ``separated`` (bool).
    """
    out = {}
    for s in SCORES:
        (mh, lo_h, _), (ml, _, hi_l) = rows[high][s], rows[low][s]
        out[s] = {"difference": str(mh - ml), "separated": bool(lo_h > hi_l)}
    return out


def ratio(a: str, b: str) -> str:
    """Return ``a / b`` rounded to two decimals, as text.

    Parameters
    ----------
    a, b : str
        Exact differences.

    Returns
    -------
    str
        The ratio with two decimals.
    """
    return str((Decimal(a) / Decimal(b)).quantize(Decimal("0.01")))


def analyse(rows: dict[str, dict]) -> dict:
    """Compute every contrast and the text-to-view ratios.

    Parameters
    ----------
    rows : dict
        Output of :func:`load_rows`.

    Returns
    -------
    dict
        ``contrasts`` (per name: rows, factor, note and per-score results) and ``ratios``.
    """
    res = {
        name: {"high": h, "low": lo, "factor": f, "note": note, **contrast(rows, h, lo)}
        for name, (h, lo, f, note) in CONTRASTS.items()
    }
    ratios = {
        f"T1/{v}:{s}": ratio(res["T1"][s]["difference"], res[v][s]["difference"])
        for v in ("V1", "V2", "N1")
        for s in SCORES
    }
    return {"contrasts": res, "ratios": ratios}


def main() -> int:
    """Write ``output/table7_contrasts.json`` and print the contrasts.

    Returns
    -------
    int
        Exit code 0.
    """
    result = {
        "status": "post hoc arithmetic on the printed Table 7 values",
        "source": str(DATA.relative_to(ROOT)),
        **analyse(load_rows()),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1) + "\n")
    for name, c in result["contrasts"].items():
        cells = "  ".join(
            f"{s}={c[s]['difference']:>7} ({'sep' if c[s]['separated'] else 'overlap'})"
            for s in SCORES
        )
        print(f"{name} {c['factor']:<11} {cells}  {c['note']}")
    for k, v in result["ratios"].items():
        print(f"{k} = {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
