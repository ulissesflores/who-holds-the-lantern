# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 4: parse the raw outputs of the read-out replication and apply the registered rules.

Summary
-------
Pure functions for the pre-registered Study 4 (``data/PREREGISTRATION.md``, section "Study 4"):
a parser for the table that upstream ``evaluate.py align`` prints, the collapse flags, the
replacement of collapsed runs, and the decision rules D, G_s and mutual 10-NN. The notebook
``colab/study4_replication.ipynb`` only trains, embeds and saves raw outputs; this module runs
locally on the downloaded folder and never trains, embeds or reruns anything.

Purpose
-------
Fix the decision procedure in code before any registered result exists, so that the verdicts
cannot depend on the data.

Conventions and choices (each marked ``registered text ambiguous:`` where it is defined)
----------------------------------------------------------------------------------------
Upstream prints fractions with four decimals. With 1,000 test captions R@1 is k/1000 and mutual
10-NN is k/10000, so the printed value is lossless. All values are parsed to ``Fraction`` and every
threshold comparison is exact, so a tie at a threshold is a tie. R@1 is converted to points
(times 100) only inside the rules that are stated in points.

Inputs
------
A folder with one sub-folder per run, ``<arm>-s<seed>`` (arm ``jepa`` or ``ntp``), each holding
``align_default.txt`` (stdout of ``evaluate.py align`` for the default read-out), for ``ntp`` also
``align_last_token.txt``; and the embedding dumps ``emb_default/embeddings/*.pt`` (for ``ntp``
also ``emb_last_token/embeddings/*.pt``) written by ``evaluate.py embed``, from which the effective
rank is computed here.

Outputs
-------
A plain dictionary (see ``decide``); ``scripts/study4_decide.py`` writes it as JSON.

How to run
----------
Imported by ``scripts/study4_decide.py``; ``uv run --project . --python 3.12 --extra dev pytest
tests/test_study4.py`` exercises it on synthetic outputs.

Status
------
Registered decision procedure (Study 4), written before any registered run.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np

ARMS = ("jepa", "ntp")
REGISTERED_SEEDS = (0, 1, 2)
REPLACEMENT_SEEDS = (3, 4)
COLLAPSE_R1 = Fraction(5, 1000)  # fraction, not points: chance is 0.001
COLLAPSE_RANK = Fraction(10)
D_REPLICATES_MAX = Fraction(2)  # points
G_MIN = Fraction(1, 4)
MKNN_LEAD_MIN = Fraction(3, 100)  # fraction of shared neighbours
RANK_EPS = 1e-5  # the constant of stable-pretraining's RankMe callback

CHOICES = (
    "registered text ambiguous: effective rank is RankMe as computed by stable-pretraining "
    "(exp of the entropy of s / sum(s) + 1e-5, uncentred), on all 2,014 validation and test "
    "embeddings (key embedding) of the final checkpoint's read-out, as upstream's RankMe callback "
    "sees them during validation (queue length 2048).",
    "registered text ambiguous: a run is collapsed when R@1 < 0.005 (a fraction) or effective rank "
    "< 10 on its primary read-out (JEPA: default; NTP: last token); the NTP pooled read-out is "
    "reported but does not decide collapse.",
    "registered text ambiguous: replacement seeds are consumed in order, 3 then 4, one per "
    "collapsed run of an arm; a replacement is never replaced (a collapsed replacement, or a "
    "third collapse, stays in the decision and is flagged).",
    "registered text ambiguous: when a replacement is required but its run is absent, no verdict "
    "is issued (status pending_replacement).",
    "registered text ambiguous: G_s uses the mean of the JEPA effective runs and the NTP run of "
    "slot s (paired within checkpoint); with mean(JEPA) - pool_s <= 0 the ratio is undefined and "
    "cannot support (c).",
    "registered text ambiguous: for mutual 10-NN, the JEPA lead is mean(JEPA) minus the NTP "
    "value of seed slot s; 'stays > 0.03' is read as the lead over NTP-[SEP] > 0.03 in every slot.",
    "registered text ambiguous: the run's R@1 and mutual 10-NN are the single epoch row of align "
    "(frozen DINOv2 against the final checkpoint's text embedding; rotation fitted on the "
    "1,014 validation pairs by 'embed --pairs flickr').",
)


class MissingRunError(FileNotFoundError):
    """Raised when one or more of the six registered runs has no usable files."""


@dataclass(frozen=True)
class ReadOut:
    """Metrics of one read-out of one final checkpoint.

    Attributes
    ----------
    r1 : fractions.Fraction
        Image-to-caption R@1 (column ``R@1``) as a fraction.
    mknn : fractions.Fraction
        Mutual 10-NN on the 1,000 test pairs.
    rank : fractions.Fraction
        Effective rank of the test-caption embeddings.
    """

    r1: Fraction
    mknn: Fraction
    rank: Fraction

    def collapsed(self) -> bool:
        """Return whether R@1 < 0.005 or the effective rank < 10.

        Returns
        -------
        bool
            True when either collapse criterion holds (strict inequalities).
        """
        return self.r1 < COLLAPSE_R1 or self.rank < COLLAPSE_RANK


@dataclass(frozen=True)
class Run:
    """One trained run with its read-outs.

    Attributes
    ----------
    arm : str
        ``"jepa"`` or ``"ntp"``.
    seed : int
        Training seed.
    primary : ReadOut
        JEPA: default pooling. NTP: last token ([SEP]).
    pooled : ReadOut or None
        NTP only: the model's default pooling.
    """

    arm: str
    seed: int
    primary: ReadOut
    pooled: ReadOut | None = None

    def collapsed(self) -> bool:
        """Return whether the run is collapsed on its primary read-out.

        Returns
        -------
        bool
            Collapse flag of ``primary``.
        """
        return self.primary.collapsed()


def effective_rank(embeddings: np.ndarray) -> float:
    """Return RankMe, as computed by stable-pretraining, of a matrix of embeddings.

    Parameters
    ----------
    embeddings : numpy.ndarray
        Rows are embeddings (not centred).

    Returns
    -------
    float
        ``exp(-sum p log p)`` with ``p = s / sum(s) + 1e-5`` over the singular values ``s``.
    """
    s = np.linalg.svd(np.asarray(embeddings, dtype=np.float64), compute_uv=False)
    p = s / s.sum() + RANK_EPS
    return float(np.exp(-np.sum(p * np.log(p))))


def parse_align(text: str) -> dict[str, Fraction]:
    """Parse the table printed by upstream ``evaluate.py align`` (one epoch row).

    Columns are selected by exact header token, so ``R@1`` is never read from ``wR@1``.
    Lines before the header (warnings, logs) are ignored.

    Parameters
    ----------
    text : str
        Full stdout of ``evaluate.py align``.

    Returns
    -------
    dict[str, fractions.Fraction]
        ``{"mknn", "R@1", "R@5", "wR@1", "wR@5", "cos"}`` of the single data row.

    Raises
    ------
    ValueError
        If no header, not exactly one data row, a missing column, or a non-finite value.
    """
    lines = text.splitlines()
    head = next(
        (i for i, ln in enumerate(lines) if {"epoch", "mknn", "R@1"} <= set(ln.split())), None
    )
    if head is None:
        raise ValueError("no align table header (epoch, mknn, R@1) in the output")
    cols = lines[head].split()
    rows = []
    for ln in lines[head + 1 :]:
        toks = ln.split()
        if len(toks) == len(cols) and re.fullmatch(r"\d+", toks[0]):
            rows.append(toks)
        elif rows:
            break
    if len(rows) != 1:
        raise ValueError(f"expected exactly one epoch row in the align table, found {len(rows)}")
    row = dict(zip(cols, rows[0], strict=True))
    out = {}
    for key in ("mknn", "R@1", "R@5", "wR@1", "wR@5", "cos"):
        if key not in row:
            raise ValueError(f"align table has no column {key!r}")
        try:
            out[key] = Fraction(row[key])
        except ValueError as err:
            raise ValueError(f"column {key!r} is not a number: {row[key]!r}") from err
    return out


def rank_from_dump(folder: Path) -> Fraction:
    """Return the effective rank of the embeddings saved by ``evaluate.py embed``.

    Parameters
    ----------
    folder : pathlib.Path
        The ``emb_<read-out>`` folder (holding ``embeddings/validation_epoch=*.pt``).

    Returns
    -------
    fractions.Fraction
        ``effective_rank`` of the ``embedding`` rows, all validation and test pairs.

    Raises
    ------
    MissingRunError
        If the folder has no embedding dump.
    """
    import torch

    files = sorted(Path(folder).glob("embeddings/validation_epoch=*_batch=*.pt"))
    if not files:
        raise MissingRunError(f"{Path(folder).parent.name}: missing {Path(folder).name}/embeddings")
    rows = [torch.load(f, map_location="cpu", weights_only=True)["embedding"] for f in files]
    return Fraction(repr(effective_rank(torch.cat(rows).double().numpy())))


def _readout(align_path: Path, emb_dir: Path) -> ReadOut:
    """Build a ``ReadOut`` from an align stdout file and an embedding folder.

    Parameters
    ----------
    align_path : pathlib.Path
        File with the full stdout of ``evaluate.py align``.
    emb_dir : pathlib.Path
        Folder with the embedding dump the alignment used.

    Returns
    -------
    ReadOut
        Parsed metrics and effective rank.
    """
    cols = parse_align(align_path.read_text())
    return ReadOut(r1=cols["R@1"], mknn=cols["mknn"], rank=rank_from_dump(emb_dir))


def load_run(outputs: Path, arm: str, seed: int) -> Run:
    """Load one run from the downloaded outputs folder.

    Parameters
    ----------
    outputs : pathlib.Path
        Folder with the ``<arm>-s<seed>`` sub-folders.
    arm : str
        ``"jepa"`` or ``"ntp"``.
    seed : int
        Training seed.

    Returns
    -------
    Run
        The parsed run.

    Raises
    ------
    MissingRunError
        If a required file is absent.
    """
    d = Path(outputs) / f"{arm}-s{seed}"
    needed = ["align_default.txt"] + (["align_last_token.txt"] if arm == "ntp" else [])
    absent = [n for n in needed if not (d / n).is_file()]
    if absent:
        raise MissingRunError(f"{d.name}: missing {', '.join(absent)}")
    if arm == "jepa":
        return Run(arm, seed, _readout(d / "align_default.txt", d / "emb_default"))
    return Run(
        arm,
        seed,
        _readout(d / "align_last_token.txt", d / "emb_last_token"),
        _readout(d / "align_default.txt", d / "emb_default"),
    )


def select_runs(outputs: Path) -> dict:
    """Load the six registered runs and apply the seed-replacement logic.

    Nothing is rerun: a collapsed run is replaced only if the replacement run is already in
    ``outputs``; otherwise it is reported as pending.

    Parameters
    ----------
    outputs : pathlib.Path
        Folder with the ``<arm>-s<seed>`` sub-folders.

    Returns
    -------
    dict
        ``registered`` and ``replacement_runs`` (every loaded run), ``effective`` (arm to list of
        runs, one per seed slot, ``None`` where a replacement is pending), ``replacements``,
        ``pending``, ``exhausted`` and ``unused``.

    Raises
    ------
    MissingRunError
        If any of the six registered runs is missing (all missing ones are listed).
    """
    outputs = Path(outputs)
    registered, missing = {}, []
    for arm in ARMS:
        for seed in REGISTERED_SEEDS:
            try:
                registered[arm, seed] = load_run(outputs, arm, seed)
            except MissingRunError as err:
                missing.append(str(err))
    if missing:
        raise MissingRunError("; ".join(missing))
    effective, replacements, pending, exhausted, used = {}, [], [], [], set()
    extra: dict[tuple[str, int], Run] = {}
    for arm in ARMS:
        pool = list(REPLACEMENT_SEEDS)
        effective[arm] = []
        for seed in REGISTERED_SEEDS:
            run = registered[arm, seed]
            if not run.collapsed():
                effective[arm].append(run)
            elif not pool:
                exhausted.append({"arm": arm, "seed": seed})
                effective[arm].append(run)
            else:
                rep_seed = pool.pop(0)
                try:
                    rep = load_run(outputs, arm, rep_seed)
                except MissingRunError:
                    pending.append(
                        {"arm": arm, "collapsed_seed": seed, "replacement_seed": rep_seed}
                    )
                    effective[arm].append(None)
                    continue
                used.add((arm, rep_seed))
                extra[arm, rep_seed] = rep
                replacements.append(
                    {
                        "arm": arm,
                        "replaced_seed": seed,
                        "replacement_seed": rep_seed,
                        "replacement_collapsed": rep.collapsed(),
                    }
                )
                effective[arm].append(rep)
    unused = []
    for arm in ARMS:
        for seed in REPLACEMENT_SEEDS:
            if (arm, seed) not in used and (outputs / f"{arm}-s{seed}").is_dir():
                unused.append({"arm": arm, "seed": seed})
    return {
        "registered": registered,
        "replacement_runs": extra,
        "effective": effective,
        "replacements": replacements,
        "pending": pending,
        "exhausted": exhausted,
        "unused": unused,
    }


def verdict_d(jepa_points: list[Fraction], ntp_points: list[Fraction]) -> tuple[Fraction, str]:
    """Apply the D rule (R@1 in points).

    Parameters
    ----------
    jepa_points : list[fractions.Fraction]
        R@1 of the JEPA runs, in points.
    ntp_points : list[fractions.Fraction]
        R@1 of the NTP-[SEP] runs, in points.

    Returns
    -------
    tuple[fractions.Fraction, str]
        ``D = mean(JEPA) - mean(NTP-[SEP])`` and ``replicates`` (D <= 2.0), ``does not
        replicate`` (min(JEPA) - max(NTP-[SEP]) > 2.0) or ``inconclusive``.
    """
    d = sum(jepa_points) / len(jepa_points) - sum(ntp_points) / len(ntp_points)
    if d <= D_REPLICATES_MAX:
        return d, "replicates"
    if min(jepa_points) - max(ntp_points) > D_REPLICATES_MAX:
        return d, "does not replicate"
    return d, "inconclusive"


def g_values(
    jepa_points: list[Fraction], sep_points: list[Fraction], pool_points: list[Fraction]
) -> list[Fraction | None]:
    """Compute ``G_s = (SEP_s - pool_s) / (mean(JEPA) - pool_s)`` per seed slot.

    Parameters
    ----------
    jepa_points : list[fractions.Fraction]
        R@1 of the JEPA runs, in points.
    sep_points : list[fractions.Fraction]
        R@1 of the NTP runs read at [SEP], in points.
    pool_points : list[fractions.Fraction]
        R@1 of the same NTP checkpoints with the default pooling, in points.

    Returns
    -------
    list[fractions.Fraction or None]
        One value per slot; ``None`` where the denominator is not positive.
    """
    mean_j = sum(jepa_points) / len(jepa_points)
    out = []
    for sep, pool in zip(sep_points, pool_points, strict=True):
        den = mean_j - pool
        out.append((sep - pool) / den if den > 0 else None)
    return out


def verdict_g(g: list[Fraction | None]) -> bool:
    """Return whether thesis (c) is supported: ``G_s > 0.25`` for every seed slot.

    Parameters
    ----------
    g : list[fractions.Fraction or None]
        Output of ``g_values``.

    Returns
    -------
    bool
        True only if no value is undefined and all exceed 0.25 (strictly).
    """
    return all(v is not None and v > G_MIN for v in g)


def verdict_mknn(
    jepa_mknn: list[Fraction], sep_mknn: list[Fraction], pool_mknn: list[Fraction]
) -> tuple[list[dict], bool]:
    """Apply the mutual 10-NN rule per seed slot.

    The audit replicates if, in every slot, the JEPA lead over NTP-[SEP] is smaller than its
    lead over NTP-pooling and is still greater than 0.03.

    Parameters
    ----------
    jepa_mknn : list[fractions.Fraction]
        Mutual 10-NN of the JEPA runs.
    sep_mknn : list[fractions.Fraction]
        Mutual 10-NN of the NTP runs read at [SEP].
    pool_mknn : list[fractions.Fraction]
        Mutual 10-NN of the same NTP checkpoints with the default pooling.

    Returns
    -------
    tuple[list[dict], bool]
        Per-slot leads and the two conditions, and whether the audit replicates on this metric.
    """
    mean_j = sum(jepa_mknn) / len(jepa_mknn)
    slots = []
    for sep, pool in zip(sep_mknn, pool_mknn, strict=True):
        lead_sep, lead_pool = mean_j - sep, mean_j - pool
        slots.append(
            {
                "lead_over_sep": lead_sep,
                "lead_over_pooling": lead_pool,
                "smaller_than_pooling_lead": lead_sep < lead_pool,
                "above_floor": lead_sep > MKNN_LEAD_MIN,
            }
        )
    ok = all(s["smaller_than_pooling_lead"] and s["above_floor"] for s in slots)
    return slots, ok


def _f(x: Fraction | None) -> float | None:
    """Return a float for a fraction, keeping ``None``.

    Parameters
    ----------
    x : fractions.Fraction or None
        Value.

    Returns
    -------
    float or None
        The float value.
    """
    return None if x is None else float(x)


def _run_row(run: Run, role: str) -> dict:
    """Return the report row of one run.

    Parameters
    ----------
    run : Run
        The run.
    role : str
        ``registered`` or ``replacement``.

    Returns
    -------
    dict
        Seed, role, metrics, collapse flag and reasons.
    """
    p = run.primary
    row = {
        "arm": run.arm,
        "seed": run.seed,
        "role": role,
        "primary_R@1": _f(p.r1),
        "primary_mknn": _f(p.mknn),
        "primary_effective_rank": _f(p.rank),
        "collapsed": run.collapsed(),
        "collapse_reasons": [
            r
            for r, hit in (
                ("R@1 < 0.005", p.r1 < COLLAPSE_R1),
                ("effective rank < 10", p.rank < COLLAPSE_RANK),
            )
            if hit
        ],
    }
    if run.pooled is not None:
        row |= {
            "pooled_R@1": _f(run.pooled.r1),
            "pooled_mknn": _f(run.pooled.mknn),
            "pooled_effective_rank": _f(run.pooled.rank),
        }
    return row


def decide(outputs: Path) -> dict:
    """Apply the registered Study 4 rules to a downloaded outputs folder.

    Parameters
    ----------
    outputs : pathlib.Path
        Folder with the ``<arm>-s<seed>`` sub-folders.

    Returns
    -------
    dict
        ``status`` (``decided`` or ``pending_replacement``), the runs used, replacements,
        pending and exhausted replacements, and, when decided, ``D``, the three verdicts and
        the per-slot evidence. Pending status carries no verdict.

    Raises
    ------
    MissingRunError
        If any of the six registered runs is missing.
    """
    sel = select_runs(outputs)
    in_use = {(r.arm, r.seed) for arm in ARMS for r in sel["effective"][arm] if r is not None}
    rows = [
        _run_row(r, role) | {"used_in_decision": (r.arm, r.seed) in in_use}
        for role, runs in (
            ("registered", sel["registered"]),
            ("replacement", sel["replacement_runs"]),
        )
        for r in runs.values()
    ]
    report = {
        "status": "pending_replacement" if sel["pending"] else "decided",
        "runs": rows,
        "replacements": sel["replacements"],
        "pending_replacements": sel["pending"],
        "replacement_exhausted": sel["exhausted"],
        "unused_replacement_runs": sel["unused"],
        "choices": list(CHOICES),
    }
    if sel["pending"]:
        return report
    jepa, ntp = sel["effective"]["jepa"], sel["effective"]["ntp"]
    j_pts = [r.primary.r1 * 100 for r in jepa]  # R@1 fraction -> points
    sep_pts = [r.primary.r1 * 100 for r in ntp]
    pool_pts = [r.pooled.r1 * 100 for r in ntp]
    d, verdict = verdict_d(j_pts, sep_pts)
    g = g_values(j_pts, sep_pts, pool_pts)
    slots, mknn_ok = verdict_mknn(
        [r.primary.mknn for r in jepa],
        [r.primary.mknn for r in ntp],
        [r.pooled.mknn for r in ntp],
    )
    report |= {
        "D_points": _f(d),
        "verdict_D": verdict,
        "G_s": [_f(v) for v in g],
        "thesis_c_supported": verdict_g(g),
        "mknn_slots": [
            {k: (_f(v) if isinstance(v, Fraction) else v) for k, v in s.items()} for s in slots
        ],
        "mknn_audit_replicates": mknn_ok,
    }
    return report
