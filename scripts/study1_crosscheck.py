# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Numerical cross-check of the independent re-derivations against the upstream theory module.

Summary
-------
On the same random finite worlds, compares ``lantern.theory`` (written from the paper) with
``prh/theory.py`` of the authors' code at the pinned commit: spectrum, Proposition 1 minimizer
and minimum, Theorem 2 sides, Theorem 3 bound and cross-modal error.

Purpose
-------
Study 1, re-derivation half: report where two independent implementations of the same
statements agree, and by how much.

Inputs
------
Network access to the upstream repository, or ``--source`` (URL or path of a mirror). The clone
goes into a temporary directory and HEAD is asserted to equal the pinned commit. Only numpy is
needed by the upstream module, which is loaded from the file without importing its package.

Outputs
-------
``output/study1/crosscheck.json``: maximum absolute differences per quantity, number of worlds,
commit, and source (``github`` or ``local-mirror``).

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study1_crosscheck.py [--source URL]``

Status
------
Post hoc cross-check of Study 1 (re-derivation half).

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from lantern import theory as th

UPSTREAM_URL = "https://github.com/galilai-group/prh-proof"
PINNED_COMMIT = "5f660895d370083eeecb6a8da86407835cf50ceb"
ROOT = Path(__file__).resolve().parents[1]
WORLDS = 60


def _git(args: list[str], cwd: Path | None = None) -> str:
    """Run git and return stdout, raising on failure.

    Parameters
    ----------
    args : list of str
        Arguments after ``git``.
    cwd : pathlib.Path, optional
        Working directory.

    Returns
    -------
    str
        Standard output.
    """
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def compare(up) -> dict:
    """Compare the two implementations on seeded random worlds.

    Parameters
    ----------
    up : module
        The upstream ``prh.theory`` module.

    Returns
    -------
    dict
        ``max_abs_diff`` per quantity and ``worlds``.
    """
    kinds = ["random", "clustered", "anticlustered"]
    worst: dict[str, float] = {}

    def upd(name: str, value: float) -> None:
        """Record the running maximum of a difference.

        Parameters
        ----------
        name : str
            Quantity name.
        value : float
            Absolute difference.
        """
        worst[name] = max(worst.get(name, 0.0), float(abs(value)))

    for seed in range(WORLDS):
        rng = np.random.default_rng(seed)
        n = int(rng.integers(8, 40))
        p, Pi1 = th.random_world(n, rng, kinds[seed % 3])
        _, Pi_other = th.random_world(n, rng, "random", p=p)
        Pi2 = th.mix_kernels(Pi1, Pi_other, 10 ** rng.uniform(-3, 0))
        k = int(rng.integers(1, 6))
        # spectrum: upstream lists mu_0 = 1 first, ours the centred mu_1 ...
        mu_up = up.spectrum(Pi1)[0]
        _, mu, _ = th.centred_eigensystem(Pi1)
        upd("spectrum_mu0_minus_1", mu_up[0] - 1.0)
        upd("spectrum_centred", np.max(np.abs(mu_up[1:] - mu)))
        # Proposition 1: minimum value and minimizer (up to rotation)
        Phi, _ = th.spectral_embedding(Pi1, k)
        Phi_up = up.spectral_solution(Pi1, k)
        upd("prop1_minimum_value", up.jepa_loss(Phi_up, Pi1) - th.optimal_value(mu, k))
        upd("prop1_loss_of_our_minimizer", up.jepa_loss(Phi, Pi1) - th.objective(Phi, Pi1))
        upd("prop1_minimizer_rotation_distance", up.rotation_distance(Phi_up, Phi, p))
        # Theorem 2
        sides = th.theorem2_sides(Pi1, Pi2, k)
        op, hs = up.kernel_mismatch(Pi1, Pi2)
        upd("thm2_operator_norm", op - sides["spec_norm"])
        upd("thm2_frobenius_norm", hs - sides["fro_norm"])
        upd("thm2_bound_rhs", up.davis_kahan_bound(Pi1, Pi2, k) - sides["rhs"])
        lhs_up = up.rotation_distance(up.spectral_solution(Pi1, k), up.spectral_solution(Pi2, k), p)
        upd("thm2_lhs", lhs_up - sides["lhs"])
        # Theorem 3
        pn = th.random_marginal(int(rng.integers(4, 9)), rng)
        q1, q2 = th.random_marginal(3, rng), th.random_marginal(4, rng)
        kk = int(rng.integers(1, 6))
        F1 = th.random_nuisance_encoder(pn, q1, kk, rng, float(rng.uniform()))
        F2 = th.random_nuisance_encoder(pn, q2, kk, rng, float(rng.uniform()))
        f1, f2 = F1.reshape(-1, kk), F2.reshape(-1, kk)
        ours = 2 * kk * (1 - th.scene_explained_fraction(F1, pn, q1))
        upd("thm3_bound", up.nuisance_bound(f1, pn, q1) - ours)
        upd(
            "thm3_cross_modal_error",
            up.cross_modal_error(f1, f2, pn, q1, q2)
            - th.paired_alignment_error(F1, F2, pn, q1, q2),
        )
    return {"worlds": WORLDS, "max_abs_diff": worst}


def main(argv: list[str] | None = None) -> int:
    """Clone the pinned upstream commit, load its theory module and compare.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; ``--source`` selects the clone source.

    Returns
    -------
    int
        Exit code (0 on success).
    """
    ap = argparse.ArgumentParser(description="Cross-check lantern.theory against upstream.")
    ap.add_argument("--source", default=UPSTREAM_URL, help="git URL or path to clone from")
    args = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "prh-proof"
        _git(["-c", "http.version=HTTP/1.1", "clone", "--quiet", args.source, str(repo)])
        _git(["checkout", "--quiet", PINNED_COMMIT], cwd=repo)
        head = _git(["rev-parse", "HEAD"], cwd=repo)
        assert head == PINNED_COMMIT, f"HEAD {head} != pinned {PINNED_COMMIT}"
        spec = importlib.util.spec_from_file_location("upstream_theory", repo / "prh" / "theory.py")
        up = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(up)
        result = compare(up)
    record = {
        "upstream": UPSTREAM_URL,
        "source": "github" if args.source == UPSTREAM_URL else "local-mirror",
        "commit": head,
        **result,
        "numpy": np.__version__,
    }
    out = ROOT / "output" / "study1" / "crosscheck.json"
    out.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
