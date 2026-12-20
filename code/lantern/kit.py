# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Census kit: a general, thin API over the Study 7 estimator for your own paired data.

Summary
-------
``census`` runs the Study 7 estimator (``lantern.study7``) on any set of feature maps in
which every item has the same number of views (captions, augmentations, paraphrases, ...).
``report_markdown`` turns the result into a plain-language summary.

Purpose
-------
Let anyone ask, of their own embeddings: how strongly do views of the same item co-vary
inside the span of these features (restricted spectrum), is the top-k subspace identified
at this sample size (C2), can the faithful end be certified (C3), and do different encoders
give the same item-level representation (C4). No estimator code is duplicated: every
number comes from ``lantern.study7`` called with its ``captions_per_image`` parameter set
to ``views_per_item``.

Conventions and choices (each marked ``Choice:`` where it is defined)
---------------------------------------------------------------------
Rows are in item-major order: all views of item 0, then all views of item 1, and so on.
Choice: the ``seed`` is applied as one random permutation of the items (the same for every
map, so the pairing is untouched) before the estimator runs; this changes the split halves
and the bootstrap draws. ``seed=0`` applies no permutation and reproduces the estimator
exactly as ``lantern.study7`` defines it. The decision thresholds are those of Study 7
(``R <= 0.05`` identified, ``R >= 0.20`` not identified, rho above 0.9 faithful end).

Inputs
------
A dict of map name to float array ``(n_items * views_per_item, d)``.

Outputs
-------
A JSON-serialisable dict (``census``) and a Markdown string (``report_markdown``).

How to run
----------
``python scripts/lantern_census.py --map a=a.npy --views-per-item 5 --out report.json``;
see ``docs/kit.md``.

Status
------
Released with the paper as a post hoc tool; it is not a registered study.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np

from lantern import study7 as s7

MIN_ITEMS_PER_HALF_MARGIN = 1
C3_LOWER_BOUND = "lower bound; position of the unrestricted operator undetermined"

LABEL_TEXT = {
    "identified": (
        "the top-k directions found on one random half of the items are, up to rotation, "
        "the same as on the other half (split-half R is at most 0.05 and below the permuted "
        "null); it does not say the directions mean anything or that no better ones exist "
        "outside your features"
    ),
    "weakly identified": (
        "split-half R is between 0.05 and 0.20, or small but not clearly below the null; "
        "the subspace is partly stable, so read single directions with caution"
    ),
    "not identified": (
        "split-half R is at least 0.20 or not below the permuted null; at this sample size "
        "the top-k subspace is not recoverable, so nothing should be read from it"
    ),
    "faithful end": (
        "the cross-fitted rho at rank k exceeds 0.9: views of the same item are almost "
        "perfectly predictable along these k directions; it still speaks only about your "
        "features"
    ),
    C3_LOWER_BOUND: (
        "rho at rank k is at most 0.9, and it is only a lower bound on what a richer feature "
        "set could reach; it does not show the underlying item signal is weak"
    ),
    "encoder-independent": (
        "R between the two maps is at most 0.05: they carry the same item-level "
        "representation up to rotation (a linear transform of one is enough to get the other)"
    ),
    "encoder-dependent": (
        "R is at least 0.20 and strictly below both permuted chance references: the maps do "
        "not agree, so the choice of encoder changes the answer; the rule does not say how "
        "much structure they share (unrelated maps land here or in mixed)"
    ),
    "mixed": (
        "R lies between the two thresholds, or is not below the chance references; neither "
        "agreement nor a clear encoder effect is shown"
    ),
}


def _as_int_ks(ks: Sequence[int]) -> tuple[int, ...]:
    """Return the sorted, de-duplicated ranks as plain ints, rejecting non-positive values.

    Parameters
    ----------
    ks : sequence of int
        Requested ranks.

    Returns
    -------
    tuple of int
        Sorted unique ranks.
    """
    out = sorted({int(k) for k in ks})
    if not out or out[0] < 1:
        raise ValueError("ks must be a non-empty collection of positive integers")
    return tuple(out)


def validate(
    maps: Mapping[str, np.ndarray],
    views_per_item: int,
    ks: Sequence[int],
    n_splits: int,
    n_boot: int,
) -> dict[str, np.ndarray]:
    """Check the inputs of ``census`` and return the maps as float64 2-D arrays.

    Parameters
    ----------
    maps : mapping
        Map name to array ``(n_items * views_per_item, d)``.
    views_per_item : int
        Views of every item (at least 2).
    ks : sequence of int
        Requested ranks.
    n_splits, n_boot : int
        Split seeds and bootstrap resamples (at least 1 each).

    Returns
    -------
    dict
        Validated float64 arrays by name.

    Raises
    ------
    ValueError
        With a message naming the offending map and quantity, if any check fails.
    """
    if not maps:
        raise ValueError("maps is empty: give at least one feature map")
    if int(views_per_item) != views_per_item or views_per_item < 2:
        raise ValueError(f"views_per_item must be an integer >= 2, got {views_per_item!r}")
    if n_splits < 1 or n_boot < 1:
        raise ValueError("n_splits and n_boot must be at least 1")
    ks = _as_int_ks(ks)
    clean: dict[str, np.ndarray] = {}
    for name, arr in maps.items():
        a = np.asarray(arr)
        if a.ndim != 2:
            raise ValueError(f"map {name!r} must be 2-D (rows, d), got shape {a.shape}")
        if not np.issubdtype(a.dtype, np.number) or np.iscomplexobj(a):
            raise ValueError(f"map {name!r} must be real numeric, got dtype {a.dtype}")
        a = a.astype(np.float64)
        if not np.isfinite(a).all():
            raise ValueError(f"map {name!r} contains NaN or infinite values")
        clean[name] = a
    rows = {a.shape[0] for a in clean.values()}
    if len(rows) != 1:
        counts = {n: a.shape[0] for n, a in clean.items()}
        raise ValueError(f"all maps need the same number of rows, got {counts}")
    n_rows = rows.pop()
    if n_rows % views_per_item:
        raise ValueError(f"{n_rows} rows are not divisible by views_per_item={views_per_item}")
    n_items = n_rows // views_per_item
    for k in ks:
        if n_items // 2 <= k + MIN_ITEMS_PER_HALF_MARGIN:
            raise ValueError(
                f"k={k} needs more items: each split half has {n_items // 2} items "
                f"(need more than {k + MIN_ITEMS_PER_HALF_MARGIN}); {n_items} items in total"
            )
        for name, a in clean.items():
            if a.shape[1] <= k:
                raise ValueError(
                    f"k={k} needs more than {k} features, map {name!r} has {a.shape[1]}"
                )
    return clean


def _clean(x: object) -> object:
    """Convert NumPy scalars and arrays to plain Python so the result serialises to JSON.

    Parameters
    ----------
    x : object
        Any nested structure of dicts, lists, tuples, NumPy values and Python scalars.

    Returns
    -------
    object
        The same structure with plain ``dict``/``list``/``float``/``int``/``str`` values.
    """
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [_clean(v) for v in x]
    if isinstance(x, np.ndarray):
        return _clean(x.tolist())
    if isinstance(x, np.generic):
        return x.item()
    return x


def _map_record(res: dict, ks: Sequence[int]) -> dict:
    """Summarise one ``analyse_map`` result as the per-map record of the census.

    Parameters
    ----------
    res : dict
        Output of ``lantern.study7.analyse_map``.
    ks : sequence of int
        Ranks to report.

    Returns
    -------
    dict
        ``spectrum`` (in-sample and cross-fitted median) and, per k, labels and numbers.
    """
    labels = s7.label_map(res, ks)
    per_k = {}
    for k in ks:
        r, nul = np.asarray(res["R"][k]), np.asarray(res["R_null"][k])
        boot = res["bootstrap"][str(k)]["rho"]
        per_k[str(k)] = {
            **labels[str(k)],
            "rho_in_sample": float(res["in_sample"][k - 1]),
            "rho_in_sample_ci95": [boot["lo"], boot["hi"]],
            "R_median": float(np.median(r)),
            "R_null_median": float(np.median(nul)),
            "R_null_p5": float(np.percentile(nul, 5)),
            "angle_max_median_deg": float(np.median(res["angle"][k])),
            "angle_max_null_median_deg": float(np.median(res["angle_null"][k])),
        }
    return {
        "spectrum": {
            "in_sample": res["in_sample"],
            "crossfit_median": res["crossfit_median"],
        },
        "by_k": per_k,
    }


def census(
    maps: Mapping[str, np.ndarray],
    views_per_item: int,
    ks: Sequence[int] = s7.KS,
    n_splits: int = s7.N_SPLITS,
    n_boot: int = s7.N_BOOT,
    seed: int = 0,
) -> dict:
    """Run the caption-census estimator on paired data of any shape.

    Parameters
    ----------
    maps : mapping
        Map name to a float array ``(n_items * views_per_item, d)`` in item-major order.
    views_per_item : int
        Number of views of every item (at least 2).
    ks : sequence of int, optional
        Ranks to label (default 32 and 128).
    n_splits : int, optional
        Random half splits, real and null (default 20).
    n_boot : int, optional
        Bootstrap resamples for the in-sample ``rho_k`` interval (default 200).
    seed : int, optional
        Item-permutation seed; 0 applies none (see the module docstring).

    Returns
    -------
    dict
        JSON-serialisable. ``settings``; ``maps`` (per map: ``spectrum`` and ``by_k`` with the
        C2/C3 labels and numbers); ``cross_map`` (only for two or more maps: per k the
        pairwise ``R``, ``chance`` references and ``C4`` pair labels, plus ``summary``).

    Raises
    ------
    ValueError
        If the inputs fail ``validate``.
    """
    ks = _as_int_ks(ks)
    clean = validate(maps, views_per_item, ks, n_splits, n_boot)
    n_items = next(iter(clean.values())).shape[0] // views_per_item
    order = np.arange(n_items) if seed == 0 else np.random.default_rng(seed).permutation(n_items)
    rows = (order[:, None] * views_per_item + np.arange(views_per_item)).ravel()
    records, reps = {}, {}
    for name, arr in clean.items():
        res, reps[name] = s7.analyse_map(arr[rows], views_per_item, ks, n_splits, n_boot)
        records[name] = _map_record(res, ks)
    out: dict = {
        "settings": {
            "n_items": n_items,
            "views_per_item": int(views_per_item),
            "ks": list(ks),
            "n_splits": int(n_splits),
            "n_boot": int(n_boot),
            "seed": int(seed),
            "maps": {n: int(a.shape[1]) for n, a in clean.items()},
        },
        "maps": records,
    }
    if len(clean) >= 2:
        cross = {}
        for k in ks:
            R, chance = s7.cross_map_R({m: reps[m][k] for m in reps})
            cross[str(k)] = {"R": R, "chance": chance, "C4": s7.label_cross_map(R, chance)}
        out["cross_map"] = {
            "by_k": cross,
            "summary": s7.summarise_c4(cross[str(ks[0])]["C4"]),
            "summary_k": ks[0],
        }
    return _clean(out)


def _f(x: float) -> str:
    """Format a float for the Markdown tables.

    Parameters
    ----------
    x : float
        Value to format.

    Returns
    -------
    str
        Three significant figures.
    """
    return f"{x:.3g}"


def report_markdown(result: dict) -> str:
    """Render a ``census`` result as a plain-language Markdown report.

    Parameters
    ----------
    result : dict
        Output of ``census``.

    Returns
    -------
    str
        Markdown with one table per map, a glossary sentence for every label that occurs,
        and the cross-map section when present.
    """
    s = result["settings"]
    lines = [
        "# Caption census report",
        "",
        f"{s['n_items']} items, {s['views_per_item']} views each, ranks {s['ks']}, "
        f"{s['n_splits']} splits, {s['n_boot']} bootstrap resamples, seed {s['seed']}. "
        "Every statement is about the span of the features you supplied and a linear head.",
        "",
    ]
    seen: list[str] = []
    for name, rec in result["maps"].items():
        lines += [
            f"## Map `{name}`",
            "",
            "| k | C2 | C3 | rho (cross-fitted) | rho (in-sample, 95% CI) | R (median) "
            "| R null (5th pct) | max angle (deg) |",
            "|---|----|----|-----|-----|-----|-----|-----|",
        ]
        for k, v in rec["by_k"].items():
            lo, hi = v["rho_in_sample_ci95"]
            c3 = "faithful end" if v["C3"] == "faithful end" else "lower bound"
            lines.append(
                f"| {k} | {v['C2']} | {c3} | {_f(v['C3_value'])} "
                f"| {_f(v['rho_in_sample'])} ({_f(lo)}, {_f(hi)}) | {_f(v['R_median'])} "
                f"| {_f(v['R_null_p5'])} | {_f(v['angle_max_median_deg'])} |"
            )
            seen += [v["C2"], v["C3"]]
        lines.append("")
    if "cross_map" in result:
        cm = result["cross_map"]
        lines += [
            "## Agreement between maps",
            "",
            "| k | pair | R | chance (a, b) | C4 |",
            "|---|------|---|---------------|----|",
        ]
        for k, v in cm["by_k"].items():
            for pair, lab in v["C4"]["pairs"].items():
                a, b = pair.split("|")
                lines.append(
                    f"| {k} | {a} vs {b} | {_f(v['R'][a][b])} "
                    f"| {_f(v['chance'][a])}, {_f(v['chance'][b])} | {lab} |"
                )
                seen.append(lab)
        lines += ["", f"Summary at k={cm['summary_k']}: **{cm['summary']}**.", ""]
    lines += ["## What the labels mean", ""]
    for label in dict.fromkeys(seen):
        short = "lower bound" if label == C3_LOWER_BOUND else label
        lines.append(f"- **{short}**: {LABEL_TEXT[label]}.")
    lines += [
        "",
        "Caveat: the permuted-pairs null is weak, so the fixed thresholds carry the decision.",
        "",
    ]
    return "\n".join(lines)
