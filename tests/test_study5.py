# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests for Study 5: every recomputed value and every verdict is pinned.

Purpose: check the arithmetic helpers on cases that can be done by hand, pin the recomputed
value and the verdict of each of the items in ``data/study5_paper_numbers.json``, and re-derive
the headline ratios with plain floating-point arithmetic as an independent check.

Inputs: ``data/study5_paper_numbers.json`` (numbers exactly as printed in the paper).
Run: ``pytest tests/test_study5.py``.
Status: registered, Study 5 (arithmetic of the paper's numbers).
Author: Carlos Ulisses Flores (ORCID 0000-0002-6034-7765).
"""

import json
import math
from decimal import Decimal

import pytest

from lantern import study5

# id -> (verdict, recomputed value as text); None for items that cannot be recomputed.
EXPECTED = {
    "S5-001": ("match", "41.6666666667"),
    "S5-002": ("match", "13.8888888889"),
    "S5-003": ("match", "435.1851851852"),
    "S5-004": ("divergence", "660.5504587156"),
    "S5-005": ("divergence", "73.3944954128"),
    "S5-006": ("match", True),
    "S5-007": ("match", True),
    "S5-008": ("match", "23.1481481481"),
    "S5-009": ("match", "1.8518518519"),
    "S5-010": ("match", "220992"),
    "S5-011": ("match", "1892160"),
    "S5-012": ("match", "11334720"),
    "S5-013": ("match", "33360000"),
    "S5-014": ("match", "109482240"),
    "S5-015": ("match", "335141888"),
    "S5-016": ("match", "29000"),
    "S5-017": ("match", "145000"),
    "S5-018": ("match", "30014"),
    "S5-019": ("match", "15007"),
    "S5-020": ("match", "2014"),
    "S5-021": ("match", "5000"),
    "S5-022": ("match", "507"),
    "S5-023": ("match", "2500"),
    "S5-024": ("match", "0.01"),
    "S5-025": ("match", "0.001"),
    "S5-026": ("match", "0.005"),
    "S5-027": ("match", "0.002"),
    "S5-028": ("match", "0.02"),
    "S5-029": ("match", "0.04"),
    "S5-030": ("match", "0.1"),
    "S5-031": ("match", "9000"),
    "S5-032": ("match", "2990"),
    "S5-033": ("match", "21600"),
    "S5-034": ("match", "43"),
    "S5-035": ("match", "981"),
    "S5-036": ("match", "224"),
    "S5-037": ("match", "178"),
    "S5-038": ("match", "0.006"),
    "S5-039": ("match", "21"),
    "S5-040": ("match", "15"),
    "S5-041": ("match", "44"),
    "S5-042": ("divergence", "12.544"),
    "S5-043": ("match", "22.08"),
    "S5-044": ("match", "25.088"),
    "S5-045": ("match", "12.672"),
    "S5-046": ("match", "20.928"),
    "S5-047": ("match", "24.448"),
    "S5-048": ("match", "12.416"),
    "S5-049": ("match", "10.88"),
    "S5-050": ("match", "88.576"),
    "S5-051": ("divergence", "126.208"),
    "S5-052": ("match", "143.36"),
    "S5-053": ("divergence", "91.648"),
    "S5-054": ("divergence", "126.464"),
    "S5-055": ("divergence", "132.352"),
    "S5-056": ("divergence", "86.784"),
    "S5-057": ("divergence", "71.168"),
    "S5-058": ("match", "64"),
    "S5-059": ("match", "256"),
    "S5-060": ("match", True),
    "S5-061": ("match", True),
    "S5-062": ("match", True),
    "S5-063": ("match", True),
    "S5-064": ("match", True),
    "S5-065": ("match", True),
    "S5-066": ("match", True),
    "S5-067": ("match", "0.9833333333"),
    "S5-068": ("match", "1.9841269841"),
    "S5-069": ("match", "1.9454545455"),
    "S5-070": ("match", "0.246"),
    "S5-071": ("match", "0.26"),
    "S5-072": ("match", "0.2336666667"),
    "S5-073": ("match", "0.242"),
    "S5-074": ("match", "0.2535"),
    "S5-075": ("match", "0.185"),
    "S5-076": ("match", "0.202"),
    "S5-077": ("match", "0.247"),
    "S5-078": ("match", "0.2616666667"),
    "S5-079": ("match", "0.248"),
    "S5-080": ("match", "0.2463333333"),
    "S5-081": ("match", "0.2546666667"),
    "S5-082": ("match", "0.2406666667"),
    "S5-083": ("match", "0.2473333333"),
    "S5-084": ("match", "36"),
    "S5-085": ("match", "3"),
    "S5-086": ("match", "2"),
    "S5-087": ("match", "1"),
    "S5-088": ("match", "-24.7967479675"),
    "S5-089": ("match", "-17.8861788618"),
    "S5-090": ("match", "0.2479674797"),
    "S5-091": ("match", "0.016"),
    "S5-092": ("match", True),
    "S5-093": ("match", ["0.23", "0.26"]),
    "S5-094": ("match", ["0.204", "0.257"]),
    "S5-095": ("match", ["0.207", "0.247"]),
    "S5-096": ("match", ["0.481", "0.489"]),
    "S5-097": ("match", "1.8496240602"),
    "S5-098": ("match", ["0.133", "0.118"]),
    "S5-099": ("match", True),
    "S5-100": ("divergence", False),
    "S5-101": ("match", "9.2093023256"),
    "S5-102": ("match", "2.5063291139"),
    "S5-103": ("match", True),
    "S5-104": ("match", True),
    "S5-105": ("match", "0.2082294264"),
    "S5-106": ("match", True),
    "S5-107": ("match", True),
    "S5-108": ("match", "3.1797973381"),
    "S5-109": ("match", "3.3000918807"),
    "S5-110": ("match", "2.8605482788"),
    "S5-111": ("match", "1.8780136487"),
    "S5-112": ("match", "0.316227766"),
    "S5-113": ("match", "16.8"),
    "S5-114": ("match", "16.8"),
    "S5-115": ("match", "5.5"),
    "S5-116": ("match", True),
    "S5-117": ("match", "64.4"),
    "S5-118": ("match", ["0.043", "70.2", "45.6", "45.4"]),
    "S5-119": ("match", "16.4"),
    "S5-120": ("match", "0.1836666667"),
    "S5-121": ("match", "0.4776666667"),
    "S5-122": ("match", "0.168"),
    "S5-123": ("match", "0.1106666667"),
    "S5-124": ("match", "0.3353333333"),
    "S5-125": ("match", "0.1246666667"),
    "S5-126": ("match", ["0.118", "0.129"]),
    "S5-127": ("match", ["0.166", "0.197"]),
    "S5-128": ("match", "2048"),
    "S5-129": ("match", "2048"),
    "S5-130": ("match", "256"),
    "S5-131": ("match", "0.01"),
    "S5-132": ("match", "2"),
    "S5-133": ("match", "2"),
    "S5-134": ("match", "1.5"),
    "S5-135": ("match", "0.5"),
    "S5-136": ("match", True),
    "S5-137": ("match", ["0.118", "0.13"]),
    "S5-138": ("match", True),
    "S5-139": ("match", True),
    "S5-140": ("match", "4.8828125"),
    "S5-141": ("match", True),
    "S5-142": ("match", True),
    "S5-143": ("divergence", "9"),
    "S5-144": ("match", "0.05"),
    "S5-145": ("match", "0.063"),
    "S5-146": ("divergence", "0.011"),
    "S5-147": ("divergence", "0.004"),
    "S5-148": ("match", "-0.003"),
    "S5-149": ("match", "0.011"),
    "S5-150": ("divergence", "0.036"),
    "S5-151": ("match", "45"),
    "S5-152": ("match", "37"),
    "S5-153": ("divergence", "47"),
    "S5-154": ("match", "18"),
    "S5-155": ("match", "0.0096166522"),
    "S5-156": ("match", "0.5724637681"),
    "S5-157": ("match", "4"),
    "S5-158": ("match", "31.3725490196"),
    "S5-159": ("match", True),
    "S5-160": ("match", True),
    "S5-161": ("match", True),
    "S5-162": ("match", True),
    "S5-163": ("match", True),
    "S5-164": ("match", True),
    "S5-165": ("match", True),
    "S5-166": ("match", True),
    "S5-167": ("match", True),
    "S5-168": ("match", True),
    "S5-169": ("match", True),
    "S5-170": ("match", ["0.092", "0.157"]),
    "S5-171": ("match", ["0.099", "0.114"]),
    "S5-172": ("match", "0.018"),
    "S5-173": ("not_recomputable", None),
    "S5-174": ("not_recomputable", None),
    "S5-175": ("not_recomputable", None),
    "S5-176": ("not_recomputable", None),
    "S5-177": ("not_recomputable", None),
    "S5-178": ("not_recomputable", None),
    "S5-179": ("not_recomputable", None),
    "S5-180": ("not_recomputable", None),
    "S5-181": ("not_recomputable", None),
    "S5-182": ("not_recomputable", None),
    "S5-183": ("not_recomputable", None),
    "S5-184": ("not_recomputable", None),
    "S5-185": ("not_recomputable", None),
}

DIVERGENCES = {
    "S5-004": True,
    "S5-005": True,
    "S5-042": True,
    "S5-051": True,
    "S5-053": True,
    "S5-054": True,
    "S5-055": True,
    "S5-056": True,
    "S5-057": True,
    "S5-100": True,
    "S5-143": False,
    "S5-146": True,
    "S5-147": True,
    "S5-150": True,
    "S5-153": False,
}


@pytest.fixture(scope="module")
def results():
    """Run the study once for the whole module."""
    return study5.run()


@pytest.fixture(scope="module")
def by_id(results):
    """Index the records by item id."""
    return {r["id"]: r for r in results["items"]}


@pytest.mark.parametrize("item_id", sorted(EXPECTED))
def test_item_verdict_and_value_are_pinned(by_id, item_id):
    """Each item keeps its verdict and its recomputed value."""
    verdict, value = EXPECTED[item_id]
    rec = by_id[item_id]
    assert rec["verdict"] == verdict
    assert rec.get("recomputed") == value


def test_every_item_is_pinned(by_id):
    """No item is missing from, or extra in, the pinned table."""
    assert set(by_id) == set(EXPECTED)


def test_summary_counts(results):
    """185 items: 157 match, 15 diverge (13 explained by input rounding), 13 not recomputable."""
    assert results["summary"] == {
        "items": 185,
        "recomputable": 172,
        "match": 157,
        "match_using_unprinted_inputs": 4,
        "divergence": 15,
        "divergence_rounding_explained": 13,
        "divergence_not_explained": 2,
        "not_recomputable": 13,
    }


def test_divergences_are_exactly_these(by_id):
    """The divergence list, with whether input rounding can explain each one."""
    found = {
        k: bool(v["rounding_explained"]) for k, v in by_id.items() if v["verdict"] == "divergence"
    }
    assert found == DIVERGENCES


def test_headline_ratios_independent_of_decimal_code(by_id):
    """Re-derive the headline multipliers with plain floats and compare with the reported digits."""
    assert abs(900 / 21.6 - 42) <= 0.5 and by_id["S5-001"]["verdict"] == "match"
    assert abs(900 / 21.6 / 3 - 14) <= 0.5 and by_id["S5-002"]["verdict"] == "match"
    assert abs(940 / 2.16 - 435) <= 0.5 and by_id["S5-003"]["verdict"] == "match"
    assert abs(72000 / 109 - 660) > 0.5  # 660.55: just outside half a unit
    assert by_id["S5-004"]["verdict"] == "divergence" and by_id["S5-004"]["lenient_match"] is True
    assert abs(8000 / 109 - 70) > 0.5 and by_id["S5-005"]["lenient_match"] is True
    assert abs(940 / 2.16 - 417) > 15  # the 900M-samples reading would not give 435


def test_parameter_counts_by_hand(by_id):
    """Free parameters of the orthonormal map and the BERT sizes."""
    assert 768 * 384 - 384 * 385 // 2 == 220_992 == int(Decimal(by_id["S5-010"]["recomputed"]))
    assert 5120 * 384 - 384 * 385 // 2 == 1_892_160 == int(Decimal(by_id["S5-011"]["recomputed"]))
    assert study5.bert_parameters(768, 12, 3072, 30522, 512, True) == 109_482_240
    assert study5.bert_parameters(1024, 24, 4096, 30522, 512, True) == 335_141_888
    for item_id in ("S5-012", "S5-013", "S5-014", "S5-015"):
        assert by_id[item_id]["verdict"] == "match"


def test_theorem3_bound_and_rounding_tie(by_id):
    """Bound at k = 32, rho = .804 is 12.544: outside 12.6 by .056, inside the interval."""
    rec = by_id["S5-042"]
    assert 2 * 32 * (1 - 0.804) == pytest.approx(12.544)
    assert rec["rounding_explained"] is True
    assert rec["interval"] == ["12.512", "12.576"]
    # .2535 is exactly half a unit from .254: the inclusive rule counts it as a match
    tie = next(r for r in by_id.values() if r["quote"].startswith("mean .254"))
    assert tie["recomputed"] == "0.2535" and tie["verdict"] == "match"


def test_spearman_one_adjacent_swap(by_id):
    """Nine ranks with one adjacent transposition give 1 - 6*2/(9*80) = .98333."""
    assert by_id["S5-067"]["recomputed"] == "0.9833333333"
    assert 1 - 6 * 2 / (9 * 80) == pytest.approx(0.98333, abs=1e-5)


def test_sigma_matches_hand_formula(by_id):
    """Sigma = (c^-2 - 1)^(1/2) for the four cosines of the paper."""
    for item_id, c in (("S5-108", 0.3), ("S5-109", 0.29), ("S5-110", 0.33), ("S5-111", 0.47)):
        assert float(by_id[item_id]["recomputed"]) == pytest.approx(math.sqrt(c**-2 - 1), abs=1e-9)


def test_the_two_unexplained_divergences(by_id):
    """Six vs nine rows and 45 vs 47 cells: no input rounding reaches the reported value."""
    assert by_id["S5-143"]["recomputed"] == "9" and by_id["S5-143"]["reported"] == "6"
    assert by_id["S5-153"]["recomputed"] == "47" and by_id["S5-153"]["reported"] == "45"
    # 'x 1/2' for 2 + 2 views: the text layer prints '12', the rendered page shows a fraction
    assert by_id["S5-135"]["recomputed"] == "0.5" and by_id["S5-135"]["verdict"] == "match"


def test_parameter_counts_flag_unprinted_inputs(by_id):
    """BERT sizes rest on a vocabulary (and depth, MLP for T, B, L) the paper does not print."""
    assert by_id["S5-013"]["unprinted_inputs"] == ["bert_vocab"]
    assert "bert_L_hidden" in by_id["S5-015"]["unprinted_inputs"]
    assert not by_id["S5-001"]["unprinted_inputs"]


@pytest.mark.parametrize(
    ("text", "value", "half"),
    [
        (".804", "0.804", "0.0005"),
        ("21.6M", "21600000", "50000"),
        ("900M", "900000000", "500000"),
        ("1,014", "1014", "0.5"),
        ("-.003", "-0.003", "0.0005"),
        ("29k", "29000", "500"),
        ("660", "660", "0.5"),
    ],
)
def test_parse_printed(text, value, half):
    """Printed numbers become exact decimals with half a unit of the last digit."""
    got, tol = study5.parse_printed(text)
    assert got == Decimal(value) and tol == Decimal(half)


def test_collapse_mark_has_no_value():
    """A collapsed run is a missing value, not a number."""
    assert study5.parse_printed("x")[0] is None
    assert study5.parse_printed("×")[0] is None


def test_average_ranks_share_ties():
    """Tied values share the mean of their ranks."""
    ranks = study5._average_ranks([Decimal(1), Decimal(2), Decimal(2), Decimal(5)])
    assert ranks == [Decimal(1), Decimal("2.5"), Decimal("2.5"), Decimal(4)]


def test_data_file_is_self_consistent():
    """Every referenced input exists, carries a location, and every input is used."""
    path = study5.DEFAULT_DATA
    data = json.loads(path.read_text())
    used = set()
    for item in data["items"]:
        assert item["op"] is None or item["op"] in study5.OPS
        used |= {k for k in study5._flatten(item["args"])}
    assert used <= set(data["inputs"])
    assert set(data["inputs"]) <= used
    assert all(v["location"] and v["printed"] for v in data["inputs"].values())
    assert len({i["id"] for i in data["items"]}) == len(data["items"])


def test_run_is_deterministic(results):
    """Two runs give the same records."""
    assert study5.run()["items"] == results["items"]
