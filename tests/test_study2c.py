# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Tests of the Study 2c machinery (worlds, operators, predictions, runner, decision rules).

Summary
-------
Checks ``lantern.study2c`` and the Study 2c scripts on the registered cell list and on small
off-registration worlds only. The registered study is never run here.

Purpose
-------
Show, before any registered cell is run, that worlds, seeds and operators match
``data/STUDY2C-PREREGISTRATION.md``, that the guards refuse what they must, and that the decision
rules behave as written on synthetic records.

Inputs
------
Seeded generators; ``data/study2c_predictions.json`` and the comparison rule of ``run_all.py``
for the one-world check.

Outputs
-------
Pass/fail per property.

How to run
----------
``uv run --project . --python 3.12 --extra dev pytest tests/test_study2c.py``

Status
------
Registered (Study 2c infrastructure).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from lantern import study2 as s2
from lantern import study2c as s2c

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import study2c_decide as decide  # noqa: E402
import study2c_parallel as parallel  # noqa: E402
import study2c_predict as predict  # noqa: E402

_spec = importlib.util.spec_from_file_location("run_all", ROOT / "run_all.py")
run_all = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_all)

P36 = np.full(36, 1 / 36)


def test_worlds_are_deterministic_and_follow_the_draw_order():
    """Tables repeat exactly; smooth A is G then b from one generator; B0 differs from A."""
    a = s2c.build_world("smooth", 3201)
    b = s2c.build_world("smooth", 3201)
    assert list(a) == ["A", "B0", "B45", "B90"]
    assert all(np.array_equal(a[m], b[m]) for m in a)
    rng = np.random.default_rng(3201)
    G = rng.normal(size=(128, 2))
    bias = rng.uniform(0.0, 2 * np.pi, size=128)
    z = np.arange(36)
    u = np.stack([z // 6, z % 6], 1) / 5
    assert np.allclose(a["A"], np.sqrt(2) * np.cos(u @ (G * [6, 1.5]).T + bias))
    assert not np.allclose(a["A"], a["B0"])
    assert a["A"].shape == (36, 128)
    un = s2c.build_world("unstructured", 3301)
    rng = np.random.default_rng(3301)
    assert np.array_equal(un["A"], rng.normal(size=(36, 128)))
    assert np.array_equal(un["B"], rng.normal(size=(36, 128)))


def test_rotation_angles_enter_the_frequencies():
    """B90 resolves the other latent coordinate: its row differences follow u2 first."""
    t = s2c.build_world("smooth", 3201)
    # Moving along i (state +6) changes A strongly (scale 6) and B90 weakly (scale 1.5).
    dA = np.linalg.norm(t["A"][6] - t["A"][0])
    dB = np.linalg.norm(t["B90"][6] - t["B90"][0])
    assert dA > dB


def test_operator_properties_and_toy_channel():
    """C is row-stochastic, the symmetrized one is symmetric, the spectrum is centred."""
    table = s2c.build_world("smooth", 3201)["A"]
    seed = [3201, 0, 4000, 1]
    C = s2c.confusion_operator(table, 4.0, 100, seed, symmetrize=False)
    assert np.allclose(C.sum(1), 1.0) and (C >= 0).all()
    S = s2c.confusion_operator(table, 4.0, 100, seed)
    assert np.allclose(S, S.T)
    w, V = s2c.top_k(S, 4)
    assert len(w) == 36 and (np.diff(w) <= 1e-12).all()
    assert np.allclose(V.mean(0), 0, atol=1e-10) and np.allclose(V.T @ V / 36, np.eye(4), atol=1e-8)
    toy = np.zeros((4, 8))
    toy[:2, 0] = 10.0
    toy[2:, 1] = 10.0
    w, V = s2c.top_k(s2c.confusion_operator(toy, 0.5, 200, [1, 0, 500, 1]), 1)
    assert w[0] == pytest.approx(1.0, abs=1e-9) and w[1] == pytest.approx(0.0, abs=1e-9)
    # The two blocks get opposite signs; which block is positive depends on how the platform
    # breaks the tie of four equal magnitudes, so the pattern is checked up to a common sign.
    assert np.allclose(np.abs(V[:, 0]), 1.0)
    assert np.allclose(V[:, 0] * np.array([1, 1, -1, -1]), V[0, 0], rtol=0, atol=1e-12)


def test_sign_of_eigenvectors_is_fixed():
    """The largest-magnitude entry of every eigenvector is positive."""
    table = s2c.build_world("unstructured", 3301)["A"]
    _, V = s2c.top_k(s2c.confusion_operator(table, 4.0, 50, [1, 0, 4000, 1]), 4)
    assert (V[np.abs(V).argmax(0), np.arange(4)] > 0).all()


def test_cell_list_and_seed_formulas():
    """42 unique cells, registered grids, and the seed formulas of section 3."""
    cells = s2c.study2c_cells()
    assert len(cells) == 42 and len(set(cells)) == 42
    assert [c[1] for c in cells[::7]] == [3201, 3202, 3203, 3301, 3302, 3303]
    assert tuple(c[2] for c in cells[:7]) == (1, 2, 3, 4, 6, 10, 16)
    assert tuple(c[2] for c in cells[21:28]) == (0.5, 1, 2, 4, 6, 10, 16)
    lay = s2c.stream_layout("smooth", s2c.PAIR_SEEDS)
    assert len(lay["init"]) == 100 and lay["names"] == ["A", "Ap", "B0", "B45", "B90"]
    assert lay["mod_index"][:5] == [0, 0, 1, 2, 3]
    assert (lay["init"][0], lay["batch"][0], lay["eval1"][0], lay["eval2"][0]) == (
        103000,
        203000,
        303000,
        403000,
    )
    assert lay["init"][-1] == 100000 + 10 * 319 + 4 and len(set(lay["init"])) == 100
    assert s2c.stream_layout("unstructured", [300])["mod_index"] == [0, 0, 1]
    assert (s2c.K, s2c.EVAL_DRAWS, s2c.MC_DRAWS, s2c.PAIR_SEEDS[0], s2c.PAIR_SEEDS[-1]) == (
        4,
        1024,
        32_000,
        300,
        319,
    )
    assert (s2c.BAND_MIN_GAP, s2c.BAND_MIN_LAMBDA, s2c.BAND_MAX_PRECISION, s2c.ALT_MIN_R) == (
        0.005,
        0.1,
        0.02,
        0.1,
    )


def test_R_identity_and_orthogonality():
    """R is 0 for an embedding against itself and against a rotation of itself."""
    rng = np.random.default_rng(0)
    A, _ = s2.whiten_states(rng.normal(size=(36, 4)), P36)
    Q, _ = np.linalg.qr(rng.normal(size=(4, 4)))
    assert s2.measure_R(A, A, P36) == pytest.approx(0, abs=1e-12)
    assert s2.measure_R(A, A @ Q, P36) == pytest.approx(0, abs=1e-12)
    B, _ = s2.whiten_states(rng.normal(size=(36, 4)), P36)
    assert 0 < s2.measure_R(A, B, P36) <= 1


def test_predictions_are_deterministic_and_have_the_registered_shape():
    """Two runs give byte-identical JSON; entries carry both replicates, V_k, cross R, PCA."""
    d1 = json.dumps(predict.build_document(40), indent=1)
    d2 = json.dumps(predict.build_document(40), indent=1)
    assert d1 == d2
    doc = json.loads(d1)
    assert len(doc["worlds"]) == 6 and doc["band"]["max_precision"] == 0.02
    w = doc["worlds"][0]
    e = w["per_sigma"][0]
    a = e["modalities"]["A"]
    assert len(a["eigenvalues"]) == 5 and len(a["eigenvalues_rep2"]) == 5
    assert a["gap_k_rep2"] == pytest.approx(a["eigenvalues_rep2"][3] - a["eigenvalues_rep2"][4])
    assert np.array(a["V_k"]).shape == (36, 4) and np.array(w["PCA_k"]).shape == (36, 4)
    assert set(e["cross"]) == {"B0", "B45", "B90"}
    assert set(doc["worlds"][3]["per_sigma"][0]["cross"]) == {"B"}
    assert predict.summarize(doc)[0]["world_seed"] == 3201


def test_sigma_star_uses_the_mean_of_the_two_replicates_and_first_on_a_tie():
    """Replicate 1 alone would pick sigma 1; the mean picks sigma 2; a tie keeps the first."""
    grid = (1.0, 2.0, 3.0)
    assert s2c.sigma_star(grid, [0.10, 0.0, 0.0], [0.0, 0.30, 0.0]) == 2.0
    assert s2c.sigma_star(grid, [0.2, 0.2, 0.0], [0.2, 0.2, 0.0]) == 1.0
    doc = predict.build_document(40)
    for w in doc["worlds"]:
        gaps = [
            (e["modalities"]["A"]["gap_k"] + e["modalities"]["A"]["gap_k_rep2"]) / 2
            for e in w["per_sigma"]
        ]
        assert w["sigma_star"] == w["per_sigma"][int(np.argmax(gaps))]["sigma"]


def test_pca_is_centred_white_signed_and_spans_the_top_singular_space():
    """PCA_k has zero mean, identity covariance, positive largest entries, the right span."""
    table = s2c.build_world("smooth", 3201)["A"]
    V = s2c.pca_k(table, 4)
    assert V.shape == (36, 4)
    assert np.allclose(V.mean(0), 0, atol=1e-10) and np.allclose(V.T @ V / 36, np.eye(4), atol=1e-8)
    assert (V[np.abs(V).argmax(0), np.arange(4)] > 0).all()
    Xc = table - table.mean(0)
    w, U = np.linalg.eigh(Xc @ Xc.T)
    top = U[:, np.argsort(w)[::-1][:4]]
    assert s2.measure_R(V, top * 6, P36) == pytest.approx(0, abs=1e-8)
    flipped = s2c.pca_k(-table, 4)
    assert np.allclose(flipped, V, atol=1e-8)


def test_alternative_flags_are_consistent_with_their_r_values():
    """Applies is R >= 0.1; discriminating is band and any applies; R(sigma_c, sigma_c) = 0."""
    for w in predict.build_document(60)["worlds"]:
        sc = w["sigma_c"]["A"]
        for e in w["per_sigma"]:
            alt = e["alternatives"]
            assert alt["pca"]["applies"] == (alt["pca"]["R"] >= 0.1)
            cont = alt["continuation"]
            assert cont["applies"] == (cont["R"] is not None and cont["R"] >= 0.1)
            assert (cont["R"] is None) == (sc is None)
            applies = alt["pca"]["applies"] or cont["applies"]
            assert alt["discriminating"] == (e["modalities"]["A"]["band"] and applies)
            if e["sigma"] == sc:
                assert cont["R"] == 0.0 and not cont["applies"]


def test_frozen_file_matches_the_code_for_one_world():
    """The committed predictions match a fresh computation of world 3201 (full draws).

    The comparison is the one ``run_all.py`` applies to the whole file (ADR 0014): flags, text
    and every value the decision rule reads must agree within ``rtol``; values whose spectral gap
    is below the band minimum may differ across linear-algebra builds and are only counted.
    """
    path = ROOT / "data" / "study2c_predictions.json"
    if not path.is_file():
        pytest.skip("predictions not generated yet")
    frozen = json.loads(path.read_text())["worlds"][0]
    fresh = json.loads(json.dumps(s2c.world_predictions("smooth", 3201)))
    ok, message = run_all.compare_study2c_predictions({"worlds": [fresh]}, {"worlds": [frozen]})
    assert ok, message


def test_cli_refusals(tmp_path, monkeypatch):
    """--run needs the env var, a recorded hash and a matching file; --smoke refuses the output."""
    argv = ["--run", "--out", str(tmp_path / "o")]
    monkeypatch.delenv(s2c.RUN_ENV, raising=False)
    assert s2c.main(argv) == 2
    monkeypatch.setenv(s2c.RUN_ENV, "1")
    prereg = tmp_path / "prereg.md"
    prereg.write_text("- Predictions: `x.json`, SHA-256 `PENDING`.\n")
    monkeypatch.setattr(s2c, "PREREG_PATH", prereg)
    assert s2c.main(argv) == 2  # placeholder hash
    prereg.write_text("- Predictions: `x.json`, SHA-256 `" + "0" * 64 + "`.\n")
    preds = tmp_path / "p.json"
    assert s2c.main([*argv, "--predictions", str(preds)]) == 2  # file missing
    preds.write_text("{}")
    assert s2c.main([*argv, "--predictions", str(preds)]) == 2  # hash differs
    assert s2c.main(["--smoke", "--out", str(s2c.REGISTERED_OUT / "x")]) == 2
    assert s2c.main([*argv, "--shard", "3/2"]) == 2
    assert not (tmp_path / "o").exists()


def test_parallel_launcher_refuses_without_the_environment(monkeypatch, tmp_path):
    """The launcher builds one command per shard and refuses without the run variable."""
    cmds = parallel.shard_commands(tmp_path, tmp_path / "p.json", 3)
    assert len(cmds) == 3 and "lantern.study2c" in cmds[0] and "2/3" in cmds[2]
    monkeypatch.delenv(parallel.RUN_ENV, raising=False)
    assert parallel.main(["--out", str(tmp_path / "o")]) == 2


def test_smoke_cell_writes_a_complete_resumable_record(tmp_path):
    """A 1-cell smoke run stores the raw means of both sets and the section 5 measures."""
    assert s2c.main(["--smoke", "--limit", "1", "--out", str(tmp_path), "--threads", "1"]) == 0
    files = list(tmp_path.glob("w*.json"))
    assert len(files) == 1 and not list(tmp_path.glob("*.tmp"))
    rec = json.loads(files[0].read_text())
    assert rec["world_seed"] >= 9000 and min(rec["pair_seeds"]) >= 900 and rec["steps"] == 50
    assert np.array(rec["eval_means_set1"]).shape == (2, 5, 36, 4)
    assert np.array(rec["eval_means_set2"]).shape == (2, 5, 36, 4)
    assert set(rec["floor"]) == {"A", "Ap", "B0", "B45", "B90"}
    assert set(rec["R_AB"]) == {"B0", "B45", "B90"} and len(rec["R_fit"]) == 2
    assert set(rec["R_fit_B"]) == {"B0", "B45", "B90"} and len(rec["R_PCA"]) == 2
    assert rec["smoke"] is True
    assert rec["nan_pairs"] == 0 and rec["eval_draws"] == 1024
    # The stored means reproduce the stored R.
    E = np.array(rec["eval_means_set1"])
    A, Ap = (s2.whiten_states(E[0, i], P36)[0] for i in (0, 1))
    assert s2.measure_R(A, Ap, P36) == pytest.approx(rec["R_AAprime"][0])
    before = files[0].stat().st_mtime_ns
    assert s2c.main(["--smoke", "--limit", "1", "--out", str(tmp_path)]) == 0
    assert files[0].stat().st_mtime_ns == before


# ---- decision rules on synthetic fixtures -------------------------------------------------


def make_preds(band=(3.0, 4.0, 6.0), faithful_gap=0.0, disc=()):
    """Build a minimal predictions document: smooth worlds with band cells, unstructured without.

    ``R_pred`` varies slightly with world and sigma so that a leave-one-out null exists and can
    differ from the formula; sigma values in ``disc`` get discriminating band cells.
    """
    base = {"B0": 0.1, "B45": 0.5, "B90": 0.8}
    worlds = []
    for fam, f in s2c.FAMILIES.items():
        for wi, ws in enumerate(f["world_seeds"]):
            per = []
            for si, sg in enumerate(f["sigmas"]):
                is_b = fam == "smooth" and sg in band
                gap = faithful_gap if si == 0 else 0.03 * is_b
                mods = {m: {"band": is_b, "gap_k": gap} for m in f["modalities"]}
                cross = {
                    m: {"R_pred": base.get(m, 0.5) + 0.01 * si + 0.005 * wi, "band": is_b}
                    for m in f["modalities"][1:]
                }
                d = bool(is_b and sg in disc)
                alt = {
                    "continuation": {"R": 0.3 if d else 0.0, "applies": d},
                    "pca": {"R": 0.4 if d else 0.0, "applies": d},
                    "discriminating": d,
                }
                per.append({"sigma": sg, "modalities": mods, "cross": cross, "alternatives": alt})
            worlds.append(
                {
                    "family": fam,
                    "world_seed": ws,
                    "faithful_sigma": f["sigmas"][0],
                    "dark_sigma": 16.0,
                    "sigma_star": 4.0,
                    "sigma_c": {"A": 3.0 if fam == "smooth" else None},
                    "per_sigma": per,
                }
            )
    return {"worlds": worlds}


def make_stats(preds, over=None):
    """Build neutral per-cell statistics, then apply ``over`` keyed by (family, world, sigma)."""
    stats = {}
    for w in preds["worlds"]:
        for e in w["per_sigma"]:
            cross = {m: c["R_pred"] for m, c in e["cross"].items()}
            stats[(w["family"], w["world_seed"], e["sigma"])] = {
                "R_AAprime_c": 0.2,
                "R_AB_c": cross,
                "R_fit_c": 0.01,
                "R_cont_c": 0.5,
                "R_PCA_c": 0.5,
                "nan_pairs": 0,
            }
    for k, v in (over or {}).items():
        stats[k].update(v)
    return stats


SM = (3201, 3202, 3203)
NAN = float("nan")


def test_h1_confirmed_partial_refuted_and_not_testable():
    """H1 verdicts on fixtures: formula exact (confirmed), 2 of 9 fits fail (partial), all fail."""
    preds = make_preds()
    out = decide.decide_h1(preds, make_stats(preds))
    assert out["verdict"] == "confirmed" and out["any_discriminating_cell"] is False
    assert "does not separate" in out["note"]
    bad = {("smooth", 3201, s): {"R_fit_c": 0.5} for s in (3.0, 4.0)}
    assert decide.decide_h1(preds, make_stats(preds, bad))["verdict"] == "partial"
    allbad = {("smooth", w, s): {"R_fit_c": 0.5} for w in SM for s in (3.0, 4.0, 6.0)}
    assert decide.decide_h1(preds, make_stats(preds, allbad))["verdict"] == "refuted"
    none = make_preds(band=())
    assert decide.decide_h1(none, make_stats(none))["verdict"] == "not testable"


def null_of(preds, world, sigma, b):
    """Independent leave-one-out null: mean R_pred of the same B in the other smooth band cells."""
    vals = [
        e["cross"][b]["R_pred"]
        for w in preds["worlds"]
        for e in w["per_sigma"]
        if w["family"] == "smooth"
        and e["cross"].get(b, {}).get("band")
        and (w["world_seed"], e["sigma"]) != (world, sigma)
    ]
    return float(np.mean(vals))


def test_h1_null_is_leave_one_out_per_family_and_b_and_blocks_confirmation():
    """Cross cells equal to their own null are within tolerance but do not beat it."""
    preds = make_preds()
    st = make_stats(preds)
    for (fam, ws, sg), s in st.items():
        if fam == "smooth" and sg in (3.0, 4.0, 6.0):
            s["R_AB_c"] = {b: null_of(preds, ws, sg, b) for b in s["R_AB_c"]}
    out = decide.decide_h1(preds, st)
    assert out["fraction_cross_confirming"] == 1.0  # the null is within the tolerance...
    assert out["fraction_formula_beats_null"] == 0.0 and out["verdict"] == "partial"
    row = next(
        c for c in out["cross_cells"] if c["cell"] == ["smooth", 3201, 3.0] and c["B"] == "B45"
    )
    assert row["null_pred"] == pytest.approx(null_of(preds, 3201, 3.0, "B45"))
    assert row["error"] > row["error_null"] == 0.0 and not row["formula_beats_null"]


def test_h1_cell_without_a_null_leaves_the_null_denominator():
    """A single band cross cell of its family and B has no null and is not counted for it."""
    preds = make_preds(band=(3.0,))
    for w in preds["worlds"]:
        if w["world_seed"] != 3201:
            for e in w["per_sigma"]:
                for c in e["cross"].values():
                    c["band"] = False
    out = decide.decide_h1(preds, make_stats(preds))
    assert len(out["cross_cells"]) == 3
    assert all(c["has_null"] is False and c["null_pred"] is None for c in out["cross_cells"])
    assert out["n_null"] == 0 and out["fraction_formula_beats_null"] is None
    assert out["verdict"] == "partial"  # an undefined fraction can neither confirm nor refute


def test_h1_tie_with_the_null_is_a_loss():
    """When the formula and its null are equally far from the data, the formula does not win."""
    preds = make_preds()
    for w in preds["worlds"]:
        for e in w["per_sigma"]:
            for c in e["cross"].values():
                c["R_pred"] = 0.5  # every null equals the formula
    out = decide.decide_h1(preds, make_stats(preds))
    assert out["fraction_cross_confirming"] == 1.0
    assert all(c["error"] == c["error_null"] == 0.0 for c in out["cross_cells"])
    assert out["fraction_formula_beats_null"] == 0.0 and out["verdict"] == "partial"


def test_h1_discrimination_pass_fail_tie_and_applicability():
    """Fit must be strictly below every alternative that applies; ties and failures count."""
    preds = make_preds(disc=(4.0,))
    key = lambda w: ("smooth", w, 4.0)  # noqa: E731
    ok = decide.decide_h1(preds, make_stats(preds))
    assert ok["any_discriminating_cell"] and ok["n_discriminating"] == 3
    assert ok["fraction_discrimination_passing"] == 1.0 and ok["verdict"] == "confirmed"
    tie = {key(3201): {"R_cont_c": 0.01}}  # equal to R_fit_c = 0.01: a loss
    out = decide.decide_h1(preds, make_stats(preds, tie))
    assert out["fraction_discrimination_passing"] == pytest.approx(2 / 3)
    assert out["verdict"] == "partial"  # 2/3 is below 80% but not below 50%
    lose_pca = {key(w): {"R_PCA_c": 0.005} for w in SM[:2]}
    out = decide.decide_h1(preds, make_stats(preds, lose_pca))
    assert out["fraction_discrimination_passing"] == pytest.approx(1 / 3)
    assert out["verdict"] == "refuted"
    # An alternative that does not apply is ignored even when it is better than the fit.
    for w in preds["worlds"]:
        for e in w["per_sigma"]:
            if e["sigma"] == 4.0:
                e["alternatives"]["pca"]["applies"] = False
    only_cont = decide.decide_h1(preds, make_stats(preds, lose_pca))
    assert only_cont["fraction_discrimination_passing"] == 1.0
    row = only_cont["discriminating_cells"][0]
    assert row["applies"] == ["continuation"] and set(row["R_alternative_c"]) == {"continuation"}


def test_h1_reports_each_family_separately():
    """Per-family fractions are present for both families; unstructured has no cells."""
    preds = make_preds()
    out = decide.decide_h1(preds, make_stats(preds))
    assert set(out["per_family"]) == {"smooth", "unstructured"}
    assert out["per_family"]["smooth"]["n_fit"] == 9
    assert out["per_family"]["unstructured"]["fraction_fit_confirming"] is None


def test_not_assessable_cells_leave_the_denominators():
    """A cell whose required median is NaN is reported and removed, not counted as a failure."""
    preds = make_preds(disc=(4.0,))
    over = {
        ("smooth", 3201, 3.0): {"R_fit_c": NAN},
        ("smooth", 3202, 3.0): {"R_AB_c": {"B0": NAN, "B45": 0.5, "B90": 0.8}},
        ("smooth", 3203, 4.0): {"R_PCA_c": NAN},
    }
    out = decide.decide_h1(preds, make_stats(preds, over))
    assert out["n_fit"] == 8 and out["fraction_fit_confirming"] == 1.0
    assert out["n_cross"] == 26 and out["n_discriminating"] == 2
    assert out["n_not_assessable"] == 3
    gone = [c for c in out["cross_cells"] if not c["assessable"]]
    assert [(c["cell"], c["B"]) for c in gone] == [(["smooth", 3202, 3.0], "B0")]
    everything = {(f, w, s): {"R_fit_c": NAN} for f, w, s in make_stats(preds)}
    assert decide.decide_h1(preds, make_stats(preds, everything))["verdict"] == "not testable"
    # H2: a world whose required median is not finite leaves the denominator.
    ok = {"R_AAprime_c": 0.01, "R_cont_c": 0.02, "R_AB_c": {"B0": 0, "B45": 0, "B90": 0.95}}
    h2 = {("smooth", w, 1.0): ok for w in SM}
    h2["smooth", 3203, 1.0] = dict(ok, R_AAprime_c=NAN)
    res = decide.decide_h2(preds, make_stats(preds, h2))
    assert [r["assessable"] for r in res["worlds"]] == [True, True, False]
    assert res["verdict"] == "confirmed"
    dead = {("smooth", w, 1.0): dict(ok, R_AAprime_c=NAN) for w in SM}
    assert decide.decide_h2(preds, make_stats(preds, dead))["verdict"] == "not testable"
    # H3, H4, H5.
    un = (3301, 3302, 3303)
    nan_all = {("unstructured", w, s): {"R_AAprime_c": NAN} for w in un for s in (0.5, 4.0, 16.0)}
    st = make_stats(preds, nan_all)
    assert decide.decide_h3(preds, st)["verdict"] == "not testable"
    assert decide.decide_h4(preds, st)["verdict"] == "not testable"
    one = {("unstructured", 3301, 0.5): {"R_AAprime_c": 0.05}}
    one.update({("unstructured", w, 0.5): {"R_AAprime_c": NAN} for w in un[1:]})
    assert decide.decide_h3(preds, make_stats(preds, one))["verdict"] == "refuted"


def test_h2_paths():
    """H2: confirmed, partial (one world passes), refuted, not testable (gap at faithful end)."""
    preds = make_preds()
    ok = {"R_AAprime_c": 0.01, "R_cont_c": 0.02, "R_AB_c": {"B0": 0, "B45": 0, "B90": 0.95}}
    over = {("smooth", w, 1.0): ok for w in (3201, 3202, 3203)}
    assert decide.decide_h2(preds, make_stats(preds, over))["verdict"] == "confirmed"
    weak = dict(ok, R_AB_c={"B0": 0, "B45": 0, "B90": 0.1})
    over["smooth", 3202, 1.0] = weak
    over["smooth", 3203, 1.0] = weak
    assert decide.decide_h2(preds, make_stats(preds, over))["verdict"] == "partial"
    refute = {("smooth", w, 1.0): {"R_AAprime_c": 0.5} for w in (3201, 3202, 3203)}
    assert decide.decide_h2(preds, make_stats(preds, refute))["verdict"] == "refuted"
    gap = make_preds(faithful_gap=0.1)
    assert decide.decide_h2(gap, make_stats(gap))["verdict"] == "not testable"
    missing = make_preds()
    for w in missing["worlds"]:
        w["sigma_c"]["A"] = None
    over = {("smooth", w, 1.0): dict(ok, R_cont_c=None) for w in (3201, 3202, 3203)}
    res = decide.decide_h2(missing, make_stats(missing, over))
    assert res["verdict"] == "refuted" and not any(r["passes"] for r in res["worlds"])


def test_h3_h4_h5_paths():
    """H3, H4 and H5 on fixtures with the three outcomes each."""
    preds = make_preds()
    un = (3301, 3302, 3303)

    def series(faith, star, dark, worlds=un):
        """Set R_c(A-A') at the faithful end, sigma* and the dark end of the given worlds."""
        out = {}
        for w in worlds:
            out["unstructured", w, 0.5] = {"R_AAprime_c": faith}
            out["unstructured", w, 4.0] = {"R_AAprime_c": star}
            out["unstructured", w, 16.0] = {"R_AAprime_c": dark}
        return out

    conf = make_stats(preds, series(0.5, 0.1, 0.5))
    assert decide.decide_h3(preds, conf)["verdict"] == "confirmed"
    assert decide.decide_h4(preds, conf)["verdict"] == "confirmed"
    flat = make_stats(preds, series(0.05, 0.05, 0.05))
    assert decide.decide_h3(preds, flat)["verdict"] == "refuted"
    assert decide.decide_h4(preds, flat)["verdict"] == "refuted"
    mid = make_stats(preds, series(0.2, 0.2, 0.2))
    assert decide.decide_h3(preds, mid)["verdict"] == "partial"
    one = make_stats(preds, series(0.5, 0.1, 0.5, worlds=un[:1]))
    assert decide.decide_h4(preds, one)["verdict"] == "partial"
    assert decide.decide_h3(preds, one)["verdict"] == "partial"

    def dark_stats(worlds_up):
        """Set R_c(A-A') at sigma* to 0.1 and at 16 to 0.2 for the listed worlds, else 0.1."""
        over = {}
        for fam, ws in [("smooth", w) for w in (3201, 3202, 3203)] + [
            ("unstructured", w) for w in un
        ]:
            over[fam, ws, 4.0] = {"R_AAprime_c": 0.1}
            over[fam, ws, 16.0] = {"R_AAprime_c": 0.2 if ws in worlds_up else 0.1}
        return make_stats(preds, over)

    every = (3201, 3202, 3203, *un)
    assert decide.decide_h5(preds, dark_stats(every))["verdict"] == "confirmed"
    assert decide.decide_h5(preds, dark_stats(()))["verdict"] == "refuted"
    assert decide.decide_h5(preds, dark_stats(every[:3]))["verdict"] == "partial"


def make_record(fam, ws, sigma, r_aa=0.3, floor=0.01):
    """Build a two-pair cell record with equal floors and neutral measures."""
    names = ["A", "Ap", "B0", "B45", "B90"] if fam == "smooth" else ["A", "Ap", "B"]
    return {
        "family": fam,
        "world_seed": ws,
        "sigma": sigma,
        "floor": {n: [floor, floor] for n in names},
        "R_AAprime": [r_aa, r_aa],
        "R_AB": {n: [0.5, 0.5] for n in names[2:]},
        "R_fit": [0.03, 0.03],
        "R_fit_B": {n: [0.04, 0.04] for n in names[2:]},
        "R_PCA": [0.2, 0.2],
        "R_cont": None,
        "nan_pairs": 0,
    }


def test_cell_stats_apply_the_floor_corrections():
    """R_c = R - (floor_X + floor_Y) / 2 per pair, then the median; fit uses floor_A / 2."""
    rec = make_record("smooth", 3201, 1.0)
    rec["floor"].update({"A": [0.1, 0.3], "Ap": [0.1, 0.1], "B90": [0.2, 0.2]})
    rec["R_AAprime"], rec["R_fit"] = [0.5, 0.7], [0.2, 0.4]
    rec["R_AB"]["B90"], rec["R_cont"] = [0.9, 0.9], [0.1, 0.1]
    st = decide.cell_stats(rec)
    assert st["R_AAprime_c"] == pytest.approx(np.median([0.5 - 0.1, 0.7 - 0.2]))
    assert st["R_AB_c"]["B90"] == pytest.approx(np.median([0.9 - 0.15, 0.9 - 0.25]))
    assert st["R_fit_c"] == pytest.approx(np.median([0.2 - 0.05, 0.4 - 0.15]))
    assert st["R_cont_c"] == pytest.approx(np.median([0.1 - 0.05, 0.1 - 0.15]))
    rec["R_AAprime"] = [float("nan"), 0.7]
    st = decide.cell_stats(rec)
    assert st["R_AAprime_c"] == pytest.approx(0.7 - 0.2) and st["dropped"]["R_AAprime"] == 1
    assert st["R_PCA_c"] == pytest.approx(np.median([0.2 - 0.05, 0.2 - 0.15]))
    assert st["R_fit_B_c"]["B90"] == pytest.approx(0.04 - 0.1)
    rec["R_AAprime"] = [float("nan")] * 2
    assert np.isnan(decide.cell_stats(rec)["R_AAprime_c"])  # no finite pair: not assessable


def test_disattenuation_is_descriptive_and_matches_the_formula():
    """1 - (1 - R) / sqrt((1 - fX)(1 - fY)) per pair, then the median; NaN for floors of 1."""
    assert decide.disattenuate(0.5, 0.19, 0.19) == pytest.approx(1 - 0.5 / 0.81)
    assert np.isnan(decide.disattenuate(0.5, 1.0, 0.1))
    rec = make_record("smooth", 3201, 1.0)
    rec["floor"].update({"A": [0.19, 0.19], "Ap": [0.19, 0.19], "B90": [0.19, 0.19]})
    rec["R_AAprime"], rec["R_AB"]["B90"] = [0.5, 0.5], [0.9, 0.9]
    d = decide.cell_stats(rec)["disattenuated"]
    assert d["AAprime"] == pytest.approx(1 - 0.5 / 0.81)
    assert d["AB"]["B90"] == pytest.approx(1 - 0.1 / 0.81)


def test_decide_end_to_end_on_records(tmp_path, monkeypatch):
    """42 synthetic records give a complete decision; a missing cell gives ``incomplete``."""
    preds = make_preds()
    recs = {
        (w["family"], w["world_seed"], e["sigma"]): make_record(
            w["family"], w["world_seed"], e["sigma"]
        )
        for w in preds["worlds"]
        for e in w["per_sigma"]
    }
    assert len(recs) == 42
    out = decide.decide(preds, recs)
    assert out["status"] == "complete" and set(out["hypotheses"]) == {f"H{i}" for i in range(1, 6)}
    assert out["hypotheses"]["H3"]["verdict"] == "partial"
    del recs["smooth", 3201, 1.0]
    assert decide.decide(preds, recs)["status"] == "incomplete"
    pf = tmp_path / "p.json"
    pf.write_text(json.dumps(preds))
    reg = tmp_path / "reg.md"
    reg.write_text(
        f"- Predictions: `x`, SHA-256 `{hashlib.sha256(pf.read_bytes()).hexdigest()}`.\n"
    )
    monkeypatch.setattr(s2c, "PREREG_PATH", reg)
    (tmp_path / "res").mkdir()
    code = decide.main(
        [
            "--results",
            str(tmp_path / "res"),
            "--predictions",
            str(pf),
            "--out",
            str(tmp_path / "d.json"),
        ]
    )
    assert code == 1 and json.loads((tmp_path / "d.json").read_text())["status"] == "incomplete"


def registered_run_records(preds):
    """Return 42 synthetic records that satisfy the integrity conditions."""
    recs = {}
    for w in preds["worlds"]:
        for e in w["per_sigma"]:
            rec = make_record(w["family"], w["world_seed"], e["sigma"])
            rec.update(smoke=False, steps=5000, pair_seeds=list(range(300, 320)), eval_draws=1024)
            recs[w["family"], w["world_seed"], e["sigma"]] = rec
    return recs


def test_integrity_refuses_a_wrong_hash_a_smoke_record_and_unregistered_settings(
    tmp_path, monkeypatch
):
    """The decision script exits 2 unless the file hash and every record match the registration."""
    preds = make_preds()
    pf = tmp_path / "p.json"
    pf.write_text(json.dumps(preds))
    reg = tmp_path / "reg.md"
    monkeypatch.setattr(s2c, "PREREG_PATH", reg)
    recs = registered_run_records(preds)
    res = tmp_path / "res"
    res.mkdir()

    def write(records):
        """Write the records as cell files, replacing earlier ones."""
        for old in res.glob("*.json"):
            old.unlink()
        for i, rec in enumerate(records.values()):
            (res / f"w{rec['world_seed']}_n36_{i}.json").write_text(json.dumps(rec))

    def run():
        """Run the decision script and return its exit code."""
        out = tmp_path / "d.json"
        return decide.main(["--results", str(res), "--predictions", str(pf), "--out", str(out)])

    write(recs)
    reg.write_text("- Predictions: `x.json`, SHA-256 `PENDING`.\n")
    assert run() == 2
    reg.write_text("- Predictions: `x.json`, SHA-256 `" + "0" * 64 + "`.\n")
    assert run() == 2
    assert not (tmp_path / "d.json").exists()
    good = hashlib.sha256(pf.read_bytes()).hexdigest()
    reg.write_text(f"- Predictions: `x.json`, SHA-256 `{good}`.\n")
    assert decide.integrity_problems(pf, recs) == []
    assert run() == 0
    for field, bad in (
        ("smoke", True),
        ("steps", 50),
        ("pair_seeds", [900, 901]),
        ("eval_draws", 64),
    ):
        broken = {k: dict(v) for k, v in recs.items()}
        broken["smooth", 3201, 1.0][field] = bad
        problems = decide.integrity_problems(pf, broken)
        assert len(problems) == 1 and field in problems[0]
        write(broken)
        assert run() == 2
    unmarked = {k: dict(v) for k, v in recs.items()}
    del unmarked["smooth", 3201, 1.0]["smoke"]
    assert decide.integrity_problems(pf, unmarked)
