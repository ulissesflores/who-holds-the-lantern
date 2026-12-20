# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the census kit (``lantern.kit`` and ``scripts/lantern_census.py``) on synthetic data.

Summary
-------
Planted low-rank item signal plus view noise gives known answers for the labels, and every
input check and the command line are exercised on small generated arrays.

Purpose
-------
Show that the kit reports identified structure when it is planted, nothing when the data are
noise, encoder independence for an invertible linear transform, partial agreement when item
signals only overlap, that bad inputs fail with clear errors, and that a fixed seed gives
identical output.

Inputs
------
None (seeded generators).

Outputs
-------
Pass/fail per property.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_kit.py``

Status
------
Released with the paper as a post hoc tool; it is not a registered study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from lantern import kit

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "lantern_census", ROOT / "scripts" / "lantern_census.py"
)
cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cli)

N, M, D = 300, 3, 16
FAST = {"ks": (2,), "n_splits": 4, "n_boot": 8}


def planted(seed: int, z: np.ndarray | None = None, rank: int = 3) -> np.ndarray:
    """Return ``(N * M, D)`` features: a low-rank item signal repeated over views plus noise.

    Parameters
    ----------
    seed : int
        Generator seed.
    z : numpy.ndarray, optional
        Item latent ``(N, rank)``; drawn when omitted.
    rank : int, optional
        Latent rank.

    Returns
    -------
    numpy.ndarray
        Item-major features.
    """
    g = np.random.default_rng(seed)
    z = g.normal(size=(N, rank)) if z is None else z
    signal = np.repeat(3.0 * z @ g.normal(size=(z.shape[1], D)), M, axis=0)
    return signal + g.normal(size=(N * M, D))


def test_planted_signal_is_identified() -> None:
    """A planted item signal is identified at small k and reaches the faithful end."""
    rec = kit.census({"a": planted(1)}, M, **FAST)["maps"]["a"]["by_k"]["2"]
    assert rec["C2"] == "identified"
    assert rec["C3"] == "faithful end"
    assert rec["R_median"] < rec["R_null_p5"]


def test_pure_noise_is_not_identified() -> None:
    """Pure noise gives no identified subspace and only a lower bound."""
    noise = np.random.default_rng(2).normal(size=(N * M, D))
    rec = kit.census({"a": noise}, M, **FAST)["maps"]["a"]["by_k"]["2"]
    assert rec["C2"] == "not identified"
    assert rec["C3"] == kit.C3_LOWER_BOUND


def test_linear_transform_is_encoder_independent() -> None:
    """An invertible linear transform of a map agrees with the map (C4)."""
    x = planted(1)
    y = x @ np.random.default_rng(3).normal(size=(D, D))
    cm = kit.census({"x": x, "y": y}, M, **FAST)["cross_map"]
    assert cm["by_k"]["2"]["C4"]["pairs"]["x|y"] == "encoder-independent"
    assert cm["summary"] == "the captions decide"


def test_unrelated_and_partial_item_signals_are_not_independent() -> None:
    """Unrelated maps never agree; partly shared item signals are labelled encoder-dependent."""
    unrelated = kit.census({"x": planted(1), "w": planted(5)}, M, **FAST)["cross_map"]
    # Unrelated maps sit at chance, so the label is "mixed" or "encoder-dependent", never agreement.
    assert unrelated["by_k"]["2"]["C4"]["pairs"]["x|w"] != "encoder-independent"
    g = np.random.default_rng(9)
    shared = g.normal(size=(N, 2))
    za = np.hstack([shared, g.normal(size=(N, 2))])
    zb = np.hstack([shared, g.normal(size=(N, 2))])
    partial = kit.census({"p": planted(11, za), "q": planted(12, zb)}, M, **FAST)["cross_map"]
    assert partial["by_k"]["2"]["C4"]["pairs"]["p|q"] == "encoder-dependent"
    assert partial["summary"] == "the encoder decides"


def test_result_is_json_and_deterministic() -> None:
    """The result serialises to JSON, repeats exactly for a fixed seed and changes with seed."""
    maps = {"a": planted(1), "b": planted(5)}
    first = kit.census(maps, M, seed=7, **FAST)
    again = kit.census(maps, M, seed=7, **FAST)
    assert json.dumps(first) == json.dumps(again)
    assert json.dumps(first) != json.dumps(kit.census(maps, M, seed=8, **FAST))


def test_report_markdown_explains_labels() -> None:
    """The report names each label that occurs and explains it."""
    x = planted(1)
    text = kit.report_markdown(kit.census({"x": x, "y": x @ np.eye(D)}, M, **FAST))
    assert "**identified**" in text and "**faithful end**" in text
    assert "**encoder-independent**" in text and "weak, so the fixed thresholds" in text


@pytest.mark.parametrize(
    ("maps", "views", "kwargs", "message"),
    [
        ({}, 3, {}, "empty"),
        ({"a": np.zeros((9, D))}, 1, {}, "views_per_item"),
        ({"a": np.zeros((9, D)), "b": np.zeros((6, D))}, 3, {}, "same number of rows"),
        ({"a": np.zeros((10, D))}, 3, {}, "not divisible"),
        ({"a": np.full((N * M, D), np.nan)}, M, {}, "NaN or infinite"),
        ({"a": np.full((N * M, D), np.inf)}, M, {}, "NaN or infinite"),
        ({"a": np.zeros(N * M)}, M, {}, "2-D"),
        ({"a": np.zeros((N * M, D))}, M, {"ks": (200,)}, "more items"),
        ({"a": np.zeros((N * M, D))}, M, {"ks": (D,)}, "features"),
        ({"a": np.zeros((N * M, D))}, M, {"ks": (0,)}, "positive"),
        ({"a": np.zeros((N * M, D))}, M, {"n_splits": 0}, "at least 1"),
    ],
)
def test_input_validation(maps: dict, views: int, kwargs: dict, message: str) -> None:
    """Every invalid input raises a ValueError with a clear message.

    Parameters
    ----------
    maps : dict
        Maps handed to ``census``.
    views : int
        ``views_per_item``.
    kwargs : dict
        Overrides of the fast settings.
    message : str
        Substring the error must contain.
    """
    with pytest.raises(ValueError, match=message):
        kit.census(maps, views, **{**FAST, **kwargs})


def test_cli_end_to_end(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The command line reads .npy files and writes the JSON and Markdown reports.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory.
    capsys : pytest.CaptureFixture
        Output capture.
    """
    x = planted(1)
    np.save(tmp_path / "x.npy", x)
    np.save(tmp_path / "y.npy", x @ np.random.default_rng(3).normal(size=(D, D)))
    argv = [
        "--map", f"x={tmp_path / 'x.npy'}", "--map", f"y={tmp_path / 'y.npy'}",
        "--views-per-item", str(M), "--k", "2", "--splits", "4", "--boot", "8",
        "--out", str(tmp_path / "r.json"), "--markdown", str(tmp_path / "r.md"),
    ]  # fmt: skip
    assert cli.main(argv) == 0
    result = json.loads((tmp_path / "r.json").read_text())
    assert result["cross_map"]["by_k"]["2"]["C4"]["pairs"]["x|y"] == "encoder-independent"
    assert "# Caption census report" in (tmp_path / "r.md").read_text()
    assert cli.main(argv[:6] + ["--k", "2", "--splits", "4", "--boot", "8"]) == 0
    assert "Map `x`" in capsys.readouterr().out


def test_cli_errors(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The command line returns 2 with a message for bad specs, files and shapes.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory.
    capsys : pytest.CaptureFixture
        Output capture.
    """
    np.save(tmp_path / "a.npy", np.zeros((10, 4)))
    path = str(tmp_path / "a.npy")
    assert cli.main(["--map", "nopath", "--views-per-item", "2"]) == 2
    assert cli.main(["--map", "a=missing.npy", "--views-per-item", "2"]) == 2
    assert cli.main(["--map", f"a={path}", "--map", f"a={path}", "--views-per-item", "2"]) == 2
    assert cli.main(["--map", f"a={path}", "--views-per-item", "3"]) == 2
    err = capsys.readouterr().err
    assert "NAME=PATH" in err and "duplicate" in err and "not divisible" in err
