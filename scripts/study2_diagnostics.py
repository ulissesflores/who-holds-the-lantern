# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Off-grid diagnostics of the Study 2 training recipe (control cells only).

Summary
-------
Three diagnostics on class-kernel control cells, run off the registered grid
(pair seeds >= 100, |Z| never 45 or 90): D1 training budget versus conditioning, D2 a fixed
evaluation-set loss versus window means for the sigma > 0 convergence rule, D3 behaviour at
other world sizes.

Purpose
-------
Provide evidence for a dated amendment to the training recipe and the sigma > 0 convergence
criterion before the registered grid is run. No registered result is produced here.

Inputs
------
Command line: one of ``d1``, ``d2``, ``d3``.

Outputs
-------
One JSON per run in ``output/study2-diagnostics/``, with the run's settings and timing.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study2_diagnostics.py d1``
(also ``d2``, ``d3``, ``recipe``)

Status
------
Post hoc development diagnostics (Study 2 infrastructure); not a registered result.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

from lantern import study2 as s2

OUT = Path(__file__).resolve().parents[1] / "output" / "study2-diagnostics"
SEEDS = [100, 101, 102, 103]
EVAL_PAIRS = 16_384
EVAL_SEED = 9_000_001
FROZEN = {"lr": 1e-3, "lr_schedule": "constant"}  # the recipe of Amendment 1 (pre-Amendment 2)


def _save(name: str, record: dict) -> None:
    """Write one diagnostic record as JSON.

    Parameters
    ----------
    name : str
        File stem.
    record : dict
        JSON-serializable record.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(record, indent=1) + "\n")


def population_logger(step: int, params: list, world: dict, mod_index: list[int]) -> dict:
    """Log the exact population loss and R of every stream (sigma = 0 cells).

    Parameters
    ----------
    step : int
        Current step (unused).
    params : list of torch.Tensor
        Stacked encoder parameters.
    world : dict
        Output of ``build_world``.
    mod_index : list of int
        Modality of each stream (first half A, second half B).

    Returns
    -------
    dict
        ``population_loss`` per stream and ``R`` per pair.
    """
    tab = torch.from_numpy(world["tables"])[torch.tensor(mod_index)]
    with torch.no_grad():
        H = s2.forward(params, tab).numpy()
    p, Pi = world["p"], world["Pi"]
    P = len(mod_index) // 2
    pop = [s2.population_loss(H[i], p, Pi) for i in range(2 * P)]
    R = [
        s2.measure_R(s2.whiten_states(H[i], p)[0], s2.whiten_states(H[P + i], p)[0], p)
        for i in range(P)
    ]
    return {"population_loss": pop, "R": R}


def make_fixed_set_logger(spec: s2.CellSpec):
    """Build a logger of the loss on a fixed large evaluation set (sigma > 0).

    The set holds 16,384 positive pairs drawn once from the pair law with a dedicated seed, with
    noise drawn once; the loss is computed exactly as in training (joint Cholesky whitening).

    Parameters
    ----------
    spec : CellSpec
        The cell (provides the pair law through ``build_world``).

    Returns
    -------
    callable
        ``log(step, params, world, mod_index)`` returning ``{"fixed_set_loss": [...]}``.
    """
    g = torch.Generator().manual_seed(EVAL_SEED)
    world = s2.build_world(spec)
    idx = torch.multinomial(
        torch.from_numpy(world["Pi"].reshape(-1)), EVAL_PAIRS, True, generator=g
    )
    z1, z2 = idx // spec.n, idx % spec.n
    noise = torch.randn(2, EVAL_PAIRS, s2.IN_DIM, generator=g, dtype=torch.float64)

    def log(step: int, params: list, world: dict, mod_index: list[int]) -> dict:
        """Evaluate the fixed-set loss of every stream.

        Parameters
        ----------
        step : int
            Current step (unused).
        params : list of torch.Tensor
            Stacked encoder parameters.
        world : dict
            Output of ``build_world``.
        mod_index : list of int
            Modality of each stream.

        Returns
        -------
        dict
            ``fixed_set_loss`` per stream.
        """
        tab = torch.from_numpy(world["tables"])
        out = []
        with torch.no_grad():
            for i, m in enumerate(mod_index):
                x = torch.cat(
                    [tab[m][z1] + spec.sigma * noise[0], tab[m][z2] + spec.sigma * noise[1]], 0
                )[None]
                H = s2.forward([t[i : i + 1] for t in params], x)
                Z = s2.whiten_joint(H)
                out.append(float(((Z[:, :EVAL_PAIRS] - Z[:, EVAL_PAIRS:]) ** 2).sum(-1).mean()))
        return {"fixed_set_loss": out}

    return log


def d1() -> None:
    """D1: ten times the budget on the cell that missed convergence (sigma 0, class 0.2, shared)."""
    for enc in ("linear", "mlp"):
        spec = s2.CellSpec(12, 3, "class", 0.2, "shared", enc, 0.0)
        t0 = time.perf_counter()
        rec = s2.run_cell(
            spec, SEEDS, steps=50_000, log_every=1000, log_fn=population_logger, **FROZEN
        )
        rec["settings"] = {"diagnostic": "D1", "steps": 50_000, "log_every": 1000, "seeds": SEEDS}
        rec["wall_seconds"] = time.perf_counter() - t0
        _save(f"d1_{enc}", rec)
        last = rec["diagnostic_log"][-1]["population_loss"]
        print(enc, "final pop loss max", max(last), "converged", rec["pair_converged"], flush=True)


def d2() -> None:
    """D2: fixed evaluation-set loss versus window means for sigma > 0."""
    for sigma in (0.1, 0.5):
        for k in (5, 11):
            spec = s2.CellSpec(12, k, "class", 0.5, "shared", "mlp", sigma)
            t0 = time.perf_counter()
            rec = s2.run_cell(
                spec, SEEDS, steps=5000, log_every=250, log_fn=make_fixed_set_logger(spec), **FROZEN
            )
            rec["settings"] = {
                "diagnostic": "D2",
                "steps": 5000,
                "log_every": 250,
                "eval_pairs": EVAL_PAIRS,
                "eval_seed": EVAL_SEED,
                "seeds": SEEDS,
            }
            rec["wall_seconds"] = time.perf_counter() - t0
            fixed = np.array([e["fixed_set_loss"] for e in rec["diagnostic_log"]])  # (20, S)
            win = np.array(rec["loss_windows_A"] + rec["loss_windows_B"]).T  # (20, S)
            rec["stability"] = {
                name: _stability(arr) for name, arr in (("fixed_set", fixed), ("window_mean", win))
            }
            _save(f"d2_sigma{sigma}_k{k}", rec)
            print(sigma, k, json.dumps(rec["stability"]), flush=True)


def _stability(arr: np.ndarray) -> dict:
    """Summarize change over the last 1,000 steps of a (20 checkpoints x streams) loss array.

    Parameters
    ----------
    arr : numpy.ndarray
        Loss at steps 250, 500, ..., 5000 for each stream.

    Returns
    -------
    dict
        Worst-case absolute and relative change between step 4,000 and 5,000, and the worst
        range (max - min) over the last five checkpoints.
    """
    a4, a5 = arr[15], arr[19]
    rng = arr[15:].max(0) - arr[15:].min(0)
    return {
        "max_abs_change_4000_to_5000": float(np.abs(a5 - a4).max()),
        "max_rel_change_4000_to_5000": float((np.abs(a5 - a4) / np.abs(a4)).max()),
        "max_range_last_1000": float(rng.max()),
        "max_rel_range_last_1000": float((rng / arr[15:].mean(0)).max()),
        "final_loss_median": float(np.median(a5)),
    }


def d3() -> None:
    """D3: class-kernel controls at |Z| = 40 (k = 4) and |Z| = 81 (k = 8), sigma = 0."""
    for n, k in ((40, 4), (81, 8)):
        for w in (0.2, 0.5):
            for arm in s2.ARMS:
                for enc in s2.ENCODERS:
                    spec = s2.CellSpec(n, k, "class", w, arm, enc, 0.0)
                    _d3_cell(spec, 5000)
    for f in sorted(OUT.glob("d3_*_steps5000.json")):
        r = json.loads(f.read_text())
        c = r["cell"]
        if c["arm"] == "shared" and c["encoder"] == "linear" and not all(r["pair_converged"]):
            _d3_cell(s2.CellSpec(**c), 20_000)


def _d3_cell(spec: s2.CellSpec, steps: int) -> None:
    """Run and save one D3 cell.

    Parameters
    ----------
    spec : CellSpec
        The cell.
    steps : int
        Training steps.
    """
    t0 = time.perf_counter()
    rec = s2.run_cell(spec, SEEDS, steps=steps, **FROZEN)
    rec["settings"] = {"diagnostic": "D3", "steps": steps, "seeds": SEEDS}
    rec["wall_seconds"] = time.perf_counter() - t0
    _save(f"d3_{spec.cell_id}_steps{steps}", rec)
    R = np.array(rec["R_primary"])
    print(
        f"{spec.cell_id} steps={steps}: median R={np.median(R):.4f} max R={R.max():.4f} "
        f"conv={sum(rec['pair_converged'])}/4 {rec['wall_seconds']:.0f}s",
        flush=True,
    )


RECIPES = [
    (1e-3, "cosine", 5000),
    (3e-3, "cosine", 5000),
    (1e-2, "cosine", 5000),
    (1e-2, "cosine", 20_000),
]


def recipe(candidates=None, cells=None, tag="recipe") -> None:
    """Compare training recipes on control cells (sigma = 0 class kernels, shared arm).

    Parameters
    ----------
    candidates : list of tuple, optional
        ``(lr, schedule, steps)`` triples; defaults to :data:`RECIPES`.
    cells : list of CellSpec, optional
        Control cells; defaults to the shared-arm cells that failed in D1 and D3.
    tag : str, optional
        File-name prefix of the saved records.
    """
    if cells is None:
        cells = [
            s2.CellSpec(n, k, "class", w, "shared", enc, 0.0)
            for (n, k) in ((12, 3), (40, 4), (81, 8))
            for w in (0.2, 0.5)
            for enc in s2.ENCODERS
        ]
    for lr, sched, steps in candidates or RECIPES:
        for spec in cells:
            t0 = time.perf_counter()
            rec = s2.run_cell(spec, SEEDS, steps=steps, lr=lr, lr_schedule=sched)
            rec["settings"] = {"diagnostic": tag, "lr": lr, "schedule": sched, "steps": steps}
            rec["wall_seconds"] = time.perf_counter() - t0
            _save(f"{tag}_{spec.cell_id}_lr{lr}_{sched}_{steps}", rec)
            R = np.array(rec["R_primary"])
            pop = np.array(rec["loss_population_A"] + rec["loss_population_B"])
            print(
                f"{tag} lr={lr} {sched} steps={steps} {spec.cell_id}: maxR={R.max():.4f} "
                f"max|pop-min|={np.abs(pop - rec['analytic_min']).max():.2e} "
                f"conv={sum(rec['pair_converged'])}/4 {rec['wall_seconds']:.0f}s",
                flush=True,
            )


def main(argv: list[str] | None = None) -> int:
    """Run one diagnostic.

    Parameters
    ----------
    argv : list of str, optional
        Arguments; the first selects ``d1``, ``d2`` or ``d3``.

    Returns
    -------
    int
        Exit code.
    """
    ap = argparse.ArgumentParser(description="Study 2 off-grid diagnostics")
    ap.add_argument("which", choices=["d1", "d2", "d3", "recipe"])
    args = ap.parse_args(argv)
    {"d1": d1, "d2": d2, "d3": d3, "recipe": recipe}[args.which]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
