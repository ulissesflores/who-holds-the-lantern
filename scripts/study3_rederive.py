# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Rebuild the Study 3 summaries (literal and per-component) from the saved spectra.

Summary
-------
Re-derives the per-threshold summaries in ``results.json`` from ``spectra.npz`` and the
recorded component counts, without repeating any eigendecomposition.

Purpose
-------
The pre-registration excludes only the global constant mode, so eigenvalue 1 keeps
multiplicity ``C - 1`` when the graph has ``C`` components (``literal``, primary). The
spectrum with one constant mode removed per component is kept as ``per_component``
(descriptive, not pre-registered).

Inputs
------
``<dir>/results.json`` and ``<dir>/spectra.npz`` as written by ``study3_run.py``.

Outputs
-------
``<dir>/results.json`` rewritten in place with ``literal`` and ``per_component`` blocks.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study3_rederive.py output/study3``

Status
------
registered, Study 3 (descriptive)

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

from lantern import study3  # noqa: E402

COUNT_KEYS = (
    "n_images",
    "n_components",
    "largest_component",
    "singleton_components",
    "asymmetric_entries_before_symmetrising",
    "removed_constant_modes",
    "max_constant_mode_deviation",
    "eig_s",
    "offdiag_nonzero_density",
)


def main() -> None:
    """Rewrite ``results.json`` with the literal and per-component summaries."""
    out = Path(sys.argv[1])
    results = json.loads((out / "results.json").read_text())
    spectra = np.load(out / "spectra.npz")
    ranks = results["ranks"]
    for name, old in results["per_tau"].items():
        lam = spectra[f"tau_{name}"]
        n_comp = old["n_components"]
        new = {k: old[k] for k in COUNT_KEYS if k in old}
        per_component = study3.summarize_spectrum(lam, ranks)
        per_component["top_eigenvalues"] = [float(x) for x in lam[: study3.TOP_KEPT]]
        new["literal"] = study3.summarize_literal(lam, n_comp, ranks)
        new["per_component"] = per_component
        results["per_tau"][name] = new
    conv = results["conventions"]
    conv.pop("constant_mode", None)
    conv["literal"] = (
        "primary, as pre-registered: only the global constant mode is removed, so with C "
        "components eigenvalue 1 keeps multiplicity C - 1 (component indicators)"
    )
    conv["per_component"] = (
        "descriptive, not pre-registered: the top eigenvalue of every component is removed, "
        "giving the spectrum of the within-component fluctuations only"
    )
    results["spectra_file_content"] = (
        "per-component non-trivial spectra; the literal spectrum prepends C - 1 ones"
    )
    results["provenance"]["summaries_rederived_from_spectra"] = True
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
