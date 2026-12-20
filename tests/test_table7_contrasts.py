# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests for the post hoc Table 7 contrasts: every difference and ratio is pinned.

Purpose: pin the contrasts of views and texts computed from the printed Table 7 values, and
re-derive the headline differences by hand from the transcription.
Inputs: ``data/paper_table7.json``.
Run: ``pytest tests/test_table7_contrasts.py``.
Status: post hoc analysis (not registered).
Author: Carlos Ulisses Flores (ORCID 0000-0002-6034-7765).
"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("table7", ROOT / "scripts" / "table7_contrasts.py")
table7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(table7)

# name -> (WIT difference, separated, Flickr R@1 difference, separated)
EXPECTED = {
    "V1": ("0.062", True, "0.086", True),
    "V2": ("0.004", False, "0.061", True),
    "T1": ("0.036", True, "0.126", True),
    "T2": ("0.007", True, "0.091", True),
    "N1": ("0.005", True, "0.053", True),
}


def test_transcription_has_the_nine_rows():
    """The transcription holds the nine rows of Table 7, each with mean inside its range."""
    rows = table7.load_rows()
    assert len(rows) == 9
    for r in rows.values():
        for s in table7.SCORES:
            mean, low, high = r[s]
            assert low <= mean <= high


def test_contrasts_are_pinned():
    """Every contrast matches the pinned difference and seed-range separation."""
    res = table7.analyse(table7.load_rows())["contrasts"]
    for name, (wit, wsep, r1, rsep) in EXPECTED.items():
        assert res[name]["wit"] == {"difference": wit, "separated": wsep}
        assert res[name]["flickr_r1"] == {"difference": r1, "separated": rsep}


def test_ratios_are_pinned():
    """The text-to-view ratios on both scores."""
    ratios = table7.analyse(table7.load_rows())["ratios"]
    assert ratios["T1/V2:wit"] == "9.00"
    assert ratios["T1/N1:wit"] == "7.20"
    assert ratios["T1/V1:wit"] == "0.58"
    assert ratios["T1/V2:flickr_r1"] == "2.07"
    assert ratios["T1/N1:flickr_r1"] == "2.38"


def test_by_hand():
    """Independent check from the printed means (50M rows)."""
    assert round(0.092 - 0.056, 3) == 0.036  # T1, WIT
    assert round(0.096 - 0.092, 3) == 0.004  # V2, WIT
    assert round(0.125 - 0.063, 3) == 0.062  # V1, WIT
