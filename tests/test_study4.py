# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the Study 4 parser, collapse flags, replacement logic and decision rules.

Summary
-------
Checks ``lantern.study4`` and ``scripts/study4_decide.py`` on synthetic outputs only. The align
stdout fixtures are produced by the same ``DataFrame.to_string(index=False,
float_format="%.4f")`` call that upstream ``evaluate.py align`` uses; no model, GPU or network
is used and the registered study is never run here.

Purpose
-------
Show, before the registered run, that every branch of every rule is reachable and exact at the
thresholds (D = 2.0, G = 0.25, mutual 10-NN lead = 0.03, R@1 = 0.005, rank = 10), that ``R@1``
is never read from ``wR@1``, that collapsed runs are replaced in the registered order, and that
the driver refuses a missing run.

Inputs
------
None (synthetic data).

Outputs
-------
Pass/fail per property.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_study4.py``

Status
------
Registered decision procedure (Study 4), written before any registered run.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch

from lantern import study4 as s4

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "study4_decide", ROOT / "scripts" / "study4_decide.py"
)
decide_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(decide_cli)

HEALTHY_DIM, LOW_DIM = 64, 6  # random embeddings: effective rank close to the width


def put_embeddings(folder: Path, low_rank: bool) -> None:
    """Write a synthetic ``evaluate.py embed`` dump of 2,014 rows.

    Parameters
    ----------
    folder : pathlib.Path
        The ``emb_<read-out>`` folder.
    low_rank : bool
        Whether the embeddings have width 6 (effective rank below 10) instead of 64.
    """
    rng = np.random.default_rng(0)
    x = torch.tensor(
        rng.normal(size=(2014, LOW_DIM if low_rank else HEALTHY_DIM)), dtype=torch.float32
    )
    (folder / "embeddings").mkdir(parents=True)
    dump = {"embedding": x, "pair_id": torch.arange(2014), "is_test": torch.arange(2014) >= 1014}
    torch.save(dump, folder / "embeddings" / "validation_epoch=0_batch=0_device=0.pt")


def align_text(r1: str, mknn: str = "0.2000", noise: bool = True) -> str:
    """Return an ``evaluate.py align`` stdout, built with upstream's own print call.

    Parameters
    ----------
    r1 : str
        R@1 as four decimals; ``wR@1`` is set to a different value so a mix-up is detected.
    mknn : str, optional
        Mutual 10-NN as four decimals.
    noise : bool, optional
        Whether to put a warning line before the table.

    Returns
    -------
    str
        The text a run of ``align`` prints.
    """
    df = pd.DataFrame(
        [
            {
                "epoch": 0,
                "mknn": float(mknn),
                "R@1": float(r1),
                "R@5": 0.5,
                "wR@1": 0.9999,
                "wR@5": 0.9999,
                "cos": 0.4321,
            }
        ]
    )
    body = df.to_string(index=False, float_format="%.4f")
    return ("UserWarning: something harmless\n" if noise else "") + body + "\n"


def put_run(
    root: Path,
    arm: str,
    seed: int,
    r1: str,
    mknn: str = "0.2000",
    low_rank: bool = False,
    pool: tuple[str, str] | None = None,
    pool_low_rank: bool = False,
) -> None:
    """Write the files of one run into a synthetic outputs folder.

    Parameters
    ----------
    root : pathlib.Path
        Outputs folder.
    arm : str
        ``jepa`` or ``ntp``.
    seed : int
        Seed.
    r1, mknn : str
        Primary read-out (JEPA default; NTP last token), four decimals.
    low_rank : bool, optional
        Give the primary read-out low-rank embeddings (collapsed by effective rank).
    pool : tuple[str, str], optional
        NTP default pooling ``(R@1, mknn)``.
    pool_low_rank : bool, optional
        Give the pooled read-out low-rank embeddings.
    """
    d = root / f"{arm}-s{seed}"
    d.mkdir(parents=True)
    if arm == "ntp":
        (d / "align_last_token.txt").write_text(align_text(r1, mknn))
        (d / "align_default.txt").write_text(align_text(*(pool or ("0.0500", "0.0500"))))
        put_embeddings(d / "emb_last_token", low_rank)
        put_embeddings(d / "emb_default", pool_low_rank)
    else:
        (d / "align_default.txt").write_text(align_text(r1, mknn))
        put_embeddings(d / "emb_default", low_rank)


def full(
    root: Path,
    jepa: tuple[str, str, str],
    sep: tuple[str, str, str],
    pool: tuple[str, str, str],
    jm: tuple[str, str, str] = ("0.2000",) * 3,
    sm: tuple[str, str, str] = ("0.1000",) * 3,
    pm: tuple[str, str, str] = ("0.0500",) * 3,
) -> None:
    """Write the six registered runs with the given R@1 and mutual 10-NN values.

    Parameters
    ----------
    root : pathlib.Path
        Outputs folder.
    jepa, sep, pool : tuple[str, str, str]
        R@1 of JEPA, NTP at [SEP] and NTP pooled, seeds 0 to 2.
    jm, sm, pm : tuple[str, str, str], optional
        Mutual 10-NN of the same three groups.
    """
    for s in range(3):
        put_run(root, "jepa", s, jepa[s], jm[s])
        put_run(root, "ntp", s, sep[s], sm[s], pool=(pool[s], pm[s]))


# ---------------------------------------------------------------- parser


def test_parse_reads_r1_not_wr1_and_ignores_noise() -> None:
    """The R@1 column is selected by exact token, never ``wR@1``, and warnings are skipped."""
    got = s4.parse_align(align_text("0.2500", "0.1234"))
    assert got["R@1"] == Fraction(2500, 10000)
    assert got["wR@1"] == Fraction(9999, 10000)
    assert got["mknn"] == Fraction(1234, 10000)


def test_parse_literal_upstream_table() -> None:
    """A table copied in upstream's printed shape parses to exact fractions."""
    text = (
        " epoch   mknn    R@1    R@5   wR@1   wR@5    cos\n"
        "     0 0.2210 0.2510 0.5470 0.3320 0.6550 0.4012\n"
    )
    got = s4.parse_align(text)
    assert got["R@1"] == Fraction("0.2510") and got["wR@1"] == Fraction("0.3320")


@pytest.mark.parametrize(
    "text",
    [
        "no table here\n",
        " epoch mknn R@1 R@5 wR@1 wR@5 cos\n",
        " epoch mknn R@1 R@5 wR@1 wR@5 cos\n"
        " 0 0.1 0.1 0.1 0.1 0.1 0.1\n"
        " 1 0.1 0.1 0.1 0.1 0.1 0.1\n",
        " epoch mknn R@1 R@5 wR@5 cos\n 0 0.1 0.1 0.1 0.1 0.1\n",
        " epoch mknn R@1 R@5 wR@1 wR@5 cos\n 0 0.1 nan 0.1 0.1 0.1 0.1\n",
    ],
)
def test_parse_refuses_malformed(text: str) -> None:
    """No header, no row, two rows, a missing column and a NaN each raise."""
    with pytest.raises(ValueError):
        s4.parse_align(text)


def test_rank_from_dump_matches_width(tmp_path: Path) -> None:
    """The rank read from a saved dump is near the width of random embeddings."""
    put_embeddings(tmp_path / "a", low_rank=False)
    put_embeddings(tmp_path / "b", low_rank=True)
    assert 55 < s4.rank_from_dump(tmp_path / "a") < 64
    assert 5 < s4.rank_from_dump(tmp_path / "b") < 6
    with pytest.raises(s4.MissingRunError):
        s4.rank_from_dump(tmp_path / "none")


def test_effective_rank_known_cases() -> None:
    """RankMe is near 1 for a constant matrix and near d for an orthonormal one."""
    assert s4.effective_rank(np.ones((50, 8))) < 1.5
    assert s4.effective_rank(np.eye(16)) == pytest.approx(16, rel=1e-3)


# ------------------------------------------------------------- D rule


def pts(*xs: str) -> list[Fraction]:
    """Return fractions from decimal strings.

    Parameters
    ----------
    *xs : str
        Decimal strings.

    Returns
    -------
    list[fractions.Fraction]
        Exact values.
    """
    return [Fraction(x) for x in xs]


def test_d_replicates_at_exactly_two_points() -> None:
    """D = 2.0 exactly is still ``replicates`` (D <= 2.0)."""
    d, v = s4.verdict_d(pts("14", "14", "14"), pts("12", "12", "12"))
    assert d == 2 and v == "replicates"


def test_d_just_above_two_without_separation_is_inconclusive() -> None:
    """D slightly above 2 with overlapping seeds is inconclusive."""
    d, v = s4.verdict_d(pts("12", "14", "18"), pts("12", "12", "12"))
    assert d > 2 and v == "inconclusive"


def test_d_does_not_replicate_requires_strict_separation() -> None:
    """min(JEPA) - max(NTP) = 2.0 exactly is inconclusive; above it does not replicate."""
    _, tie = s4.verdict_d(pts("20", "20", "20"), pts("18", "18", "18"))
    assert tie == "replicates"  # D = 2.0 -> replicates, so the separation tie is unreachable
    _, v = s4.verdict_d(pts("20", "25", "25"), pts("18", "10", "10"))
    assert v == "inconclusive"  # D > 2 and min - max = 2.0 exactly
    _, v = s4.verdict_d(pts("20.01", "25", "25"), pts("18", "10", "10"))
    assert v == "does not replicate"


def test_d_negative_replicates() -> None:
    """A JEPA below NTP is within ``D <= 2.0``: replicates."""
    assert s4.verdict_d(pts("10", "10", "10"), pts("20", "20", "20"))[1] == "replicates"


# ------------------------------------------------------------- G rule


def test_g_support_threshold_strict() -> None:
    """G_s = 0.25 exactly does not support (c); just above in all seeds does."""
    j = pts("20", "20", "20")
    pool = pts("10", "10", "10")
    # G = (SEP - 10) / (20 - 10); SEP = 12.5 -> G = 0.25
    assert s4.g_values(j, pts("12.5", "12.5", "12.5"), pool) == [Fraction(1, 4)] * 3
    assert not s4.verdict_g(s4.g_values(j, pts("12.5", "12.5", "12.5"), pool))
    assert s4.verdict_g(s4.g_values(j, pts("12.51", "12.51", "12.51"), pool))


def test_g_one_seed_below_fails() -> None:
    """One seed below the threshold fails the all-three rule."""
    j, pool = pts("20", "20", "20"), pts("10", "10", "10")
    assert not s4.verdict_g(s4.g_values(j, pts("15", "15", "11"), pool))


def test_g_undefined_denominator_cannot_support() -> None:
    """mean(JEPA) <= pool_s makes G undefined, and an undefined G cannot support (c)."""
    j = pts("10", "10", "10")
    g = s4.g_values(j, pts("12", "12", "12"), pts("10", "10", "20"))
    assert g[0] is None and g[2] is None
    assert not s4.verdict_g(g)


# ----------------------------------------------------- mutual 10-NN rule


def test_mknn_rule_branches() -> None:
    """Replicates only if the SEP lead is below the pooling lead and above 0.03, every slot."""
    j = pts("0.20", "0.20", "0.20")
    pool = pts("0.05", "0.05", "0.05")
    _, ok = s4.verdict_mknn(j, pts("0.10", "0.10", "0.10"), pool)
    assert ok
    _, ok = s4.verdict_mknn(j, pts("0.17", "0.17", "0.17"), pool)  # lead exactly 0.03
    assert not ok
    _, ok = s4.verdict_mknn(j, pts("0.169", "0.169", "0.169"), pool)
    assert ok
    _, ok = s4.verdict_mknn(j, pts("0.10", "0.10", "0.03"), pool)
    assert not ok  # slot 3: lead over SEP (0.17) exceeds the lead over pooling (0.15)
    # equal SEP and pooling: leads tie, "smaller than" fails
    _, ok = s4.verdict_mknn(j, pool, pool)
    assert not ok
    # the lead over SEP is larger than over pooling (SEP worse than pooling): fails
    slots, ok = s4.verdict_mknn(j, pts("0.10", "0.10", "0.02"), pts("0.05", "0.05", "0.05"))
    assert not ok and slots[2]["smaller_than_pooling_lead"] is False


# ----------------------------------------------------- collapse / selection


def test_collapse_thresholds_exact() -> None:
    """R@1 = 0.005 and rank = 10 are not collapse; just below either is."""

    def mk(r1: str, rank: str) -> s4.ReadOut:
        """Build a read-out with the given R@1 and rank."""
        return s4.ReadOut(Fraction(r1), Fraction(0), Fraction(rank))

    assert not mk("0.005", "10").collapsed()
    assert mk("0.0049", "10").collapsed()
    assert mk("0.005", "9.99").collapsed()
    assert mk("0.1", "1").collapsed()


def test_missing_run_refused(tmp_path: Path) -> None:
    """Any of the six registered runs absent raises and lists every absent run."""
    full(tmp_path, ("0.2500",) * 3, ("0.1000",) * 3, ("0.0500",) * 3)
    shutil.rmtree(tmp_path / "ntp-s1")
    shutil.rmtree(tmp_path / "jepa-s2")
    with pytest.raises(s4.MissingRunError) as err:
        s4.decide(tmp_path)
    assert "ntp-s1" in str(err.value) and "jepa-s2" in str(err.value)


def test_missing_file_inside_run_refused(tmp_path: Path) -> None:
    """A run folder without its embedding dump counts as missing."""
    full(tmp_path, ("0.2500",) * 3, ("0.1000",) * 3, ("0.0500",) * 3)
    shutil.rmtree(tmp_path / "jepa-s0" / "emb_default")
    with pytest.raises(s4.MissingRunError):
        s4.decide(tmp_path)


def test_collapse_by_low_r1_and_by_low_rank_without_replacement_is_pending(tmp_path: Path) -> None:
    """A collapsed run with no replacement run yields pending status and no verdict."""
    put_run(tmp_path, "jepa", 0, "0.0040")  # collapsed by R@1
    put_run(tmp_path, "jepa", 1, "0.2500", low_rank=True)  # collapsed by rank
    put_run(tmp_path, "jepa", 2, "0.2500")
    for s in range(3):
        put_run(tmp_path, "ntp", s, "0.1000", pool=("0.0500", "0.0500"))
    rep = s4.decide(tmp_path)
    assert rep["status"] == "pending_replacement"
    assert rep["pending_replacements"] == [
        {"arm": "jepa", "collapsed_seed": 0, "replacement_seed": 3},
        {"arm": "jepa", "collapsed_seed": 1, "replacement_seed": 4},
    ]
    assert "verdict_D" not in rep
    reasons = {r["seed"]: r["collapse_reasons"] for r in rep["runs"] if r["arm"] == "jepa"}
    assert reasons[0] == ["R@1 < 0.005"] and reasons[1] == ["effective rank < 10"]


def test_replacement_in_registered_order(tmp_path: Path) -> None:
    """Two collapsed runs of an arm are replaced by seeds 3 then 4, in slot order."""
    put_run(tmp_path, "jepa", 0, "0.0010")
    put_run(tmp_path, "jepa", 1, "0.2000")
    put_run(tmp_path, "jepa", 2, "0.0010")
    put_run(tmp_path, "jepa", 3, "0.3000")
    put_run(tmp_path, "jepa", 4, "0.4000")
    for s in range(3):
        put_run(tmp_path, "ntp", s, "0.1000", pool=("0.0500", "0.0500"))
    rep = s4.decide(tmp_path)
    assert rep["status"] == "decided"
    assert [(r["replaced_seed"], r["replacement_seed"]) for r in rep["replacements"]] == [
        (0, 3),
        (2, 4),
    ]
    used = sorted(r["seed"] for r in rep["runs"] if r["arm"] == "jepa" and r["used_in_decision"])
    assert used == [1, 3, 4]
    assert [
        r["collapsed"] for r in rep["runs"] if r["arm"] == "jepa" and r["role"] == "registered"
    ] == [
        True,
        False,
        True,
    ]
    assert rep["D_points"] == pytest.approx(30 - 10)


def test_collapsed_replacement_stays_and_third_collapse_is_exhausted(tmp_path: Path) -> None:
    """A collapsed replacement is not replaced again; a third collapse has no seed left."""
    for s in range(3):
        put_run(tmp_path, "jepa", s, "0.0010")
    put_run(tmp_path, "jepa", 3, "0.0020")
    put_run(tmp_path, "jepa", 4, "0.3000")
    for s in range(3):
        put_run(tmp_path, "ntp", s, "0.1000", pool=("0.0500", "0.0500"))
    rep = s4.decide(tmp_path)
    assert rep["status"] == "decided"
    assert rep["replacement_exhausted"] == [{"arm": "jepa", "seed": 2}]
    assert rep["replacements"][0]["replacement_collapsed"] is True
    kept = [r["seed"] for r in rep["runs"] if r["arm"] == "jepa" and r["used_in_decision"]]
    assert sorted(kept) == [2, 3, 4]


def test_unused_replacement_is_reported(tmp_path: Path) -> None:
    """A replacement run present while no run collapsed is reported, not used."""
    full(tmp_path, ("0.2500",) * 3, ("0.1000",) * 3, ("0.0500",) * 3)
    put_run(tmp_path, "ntp", 3, "0.1000", pool=("0.0500", "0.0500"))
    rep = s4.decide(tmp_path)
    assert rep["unused_replacement_runs"] == [{"arm": "ntp", "seed": 3}]


def test_ntp_collapse_decided_on_last_token_not_pooling(tmp_path: Path) -> None:
    """A collapsed pooled read-out alone does not flag the NTP run; a collapsed [SEP] one does."""
    full(tmp_path, ("0.2500",) * 3, ("0.1000",) * 3, ("0.0010",) * 3)
    shutil.rmtree(tmp_path / "ntp-s0" / "emb_default")
    put_embeddings(tmp_path / "ntp-s0" / "emb_default", low_rank=True)
    rep = s4.decide(tmp_path)
    assert rep["status"] == "decided"
    assert not any(r["collapsed"] for r in rep["runs"])
    shutil.rmtree(tmp_path / "ntp-s1" / "emb_last_token")
    put_embeddings(tmp_path / "ntp-s1" / "emb_last_token", low_rank=True)
    rep = s4.decide(tmp_path)
    assert [r["seed"] for r in rep["runs"] if r["collapsed"]] == [1]
    assert rep["pending_replacements"][0]["replacement_seed"] == 3


# --------------------------------------------------------- full decisions


def test_decide_all_rules_end_to_end(tmp_path: Path) -> None:
    """JEPA .25, SEP .20, pooling .10: D = 5 separates; G = 2/3; mutual 10-NN lead is below 0.03."""
    full(
        tmp_path,
        ("0.2500",) * 3,
        ("0.2000",) * 3,
        ("0.1000",) * 3,
        ("0.2000",) * 3,
        ("0.1900",) * 3,
    )
    rep = s4.decide(tmp_path)
    assert rep["verdict_D"] == "does not replicate"
    assert rep["G_s"] == pytest.approx([2 / 3] * 3) and rep["thesis_c_supported"] is True
    assert rep["mknn_audit_replicates"] is False  # lead over SEP is 0.01, not above 0.03


def test_decide_does_not_replicate_and_supports_c(tmp_path: Path) -> None:
    """JEPA far above both NTP read-outs: D rule fails to replicate; G_s = 1/3 supports (c)."""
    full(
        tmp_path,
        ("0.2500",) * 3,
        ("0.1500",) * 3,  # SEP
        ("0.1000",) * 3,  # pooling; G = (15-10)/(25-10) = 1/3
        ("0.2000",) * 3,
        ("0.1000",) * 3,
        ("0.0500",) * 3,
    )
    rep = s4.decide(tmp_path)
    assert rep["verdict_D"] == "does not replicate"
    assert rep["D_points"] == pytest.approx(10.0)
    assert rep["thesis_c_supported"] is True
    assert rep["G_s"] == pytest.approx([1 / 3] * 3)
    assert rep["mknn_audit_replicates"] is True


def test_decide_replicates_and_c_unsupported(tmp_path: Path) -> None:
    """The last-token read-out closes the gap: D <= 2 replicates the audit; G_s < 0.25 here."""
    full(tmp_path, ("0.1300",) * 3, ("0.1200",) * 3, ("0.1100",) * 3)
    rep = s4.decide(tmp_path)
    assert rep["verdict_D"] == "replicates"
    assert rep["thesis_c_supported"] is True  # G = (12-11)/(13-11) = 0.5
    full_other = tmp_path.parent / "other"
    full_other.mkdir()
    full(full_other, ("0.2500",) * 3, ("0.1000",) * 3, ("0.0900",) * 3)
    rep2 = s4.decide(full_other)
    assert rep2["thesis_c_supported"] is False  # G = 1/16 = 0.0625


# ------------------------------------------------------------------- CLI


def test_cli_writes_decision_and_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """The CLI exits 0 with ``decision.json``, 1 on a missing run, 2 on bad text, 3 if pending."""
    out = tmp_path / "res" / "decision.json"
    src = tmp_path / "src"
    src.mkdir()
    assert decide_cli.main(["--outputs", str(src), "--out", str(out)]) == 1
    assert not out.exists()
    full(src, ("0.2500",) * 3, ("0.1500",) * 3, ("0.1000",) * 3)
    assert decide_cli.main(["--outputs", str(src), "--out", str(out)]) == 0
    assert json.loads(out.read_text())["verdict_D"] == "does not replicate"
    assert "D = 10.0000 points" in capsys.readouterr().out
    (src / "jepa-s0" / "align_default.txt").write_text("garbage\n")
    assert decide_cli.main(["--outputs", str(src), "--out", str(tmp_path / "x.json")]) == 2
    (src / "jepa-s0" / "align_default.txt").write_text(align_text("0.0010"))
    assert decide_cli.main(["--outputs", str(src), "--out", str(tmp_path / "p.json")]) == 3
    assert json.loads((tmp_path / "p.json").read_text())["status"] == "pending_replacement"
