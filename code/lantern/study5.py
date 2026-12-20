# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Study 5: recompute every derived number of the paper from its own primary quantities.

Summary
-------
Reads ``data/study5_paper_numbers.json`` (inputs exactly as printed in Balestriero and LeCun,
arXiv:2610.39302v1, each with its location) and recomputes every derived number: ratios,
differences, percentages, means of table rows, bounds evaluated at stated parameters, parameter
counts and counts of runs or samples. Arithmetic is exact (``decimal``), so a verdict never
depends on floating-point rounding.

Purpose
-------
Pre-registered Study 5: "Every number quoted from the paper is recomputed from primary
quantities in its tables and parameters. Tolerance: half a unit of the last reported digit."
The tolerance is applied to the printed (reported) value and is inclusive (a difference of
exactly half a unit is a match). Every item gets one of three verdicts: ``match``,
``divergence`` or ``not_recomputable``. Because most inputs are themselves rounded in the
paper, each divergence also carries ``rounding_explained``: true when the reported value is
reachable if every printed input is moved anywhere inside its own half-unit rounding interval.
The verdict is the strict point verdict; ``rounding_explained`` never changes it.

Inputs
------
The JSON file above. Each item names an operation from ``OPS``, the input identifiers it
consumes, the reported value, and its location and quotation in the paper.

Outputs
-------
A dictionary (``run``) with the summary counts and one record per item: recomputed value,
tolerance, absolute difference, verdict, rounding interval and explanation flag.

How to run
----------
``uv run --project . --python 3.12 --extra dev python scripts/study5_run.py`` writes
``output/study5/results.json``; ``pytest tests/test_study5.py`` pins every value.

Status
------
registered, Study 5 (arithmetic of the paper's numbers)

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.

Notes
-----
Rounding convention for the tolerance of a reported integer ending in zero (for example
"660" or "70"): the pre-registered rule reads the last written digit, so the tolerance is
0.5. The record also states, as ``lenient_match``, whether the item would match if the trailing
zero were read as a rounding digit (tolerance 5). Verbal quantities ("a quarter", "twice") are
entered as the number they stand for with one significant figure beyond the verbal form.
"""

from __future__ import annotations

import hashlib
import json
from decimal import Decimal, localcontext
from itertools import product
from pathlib import Path

PRECISION = 50
DEFAULT_DATA = Path(__file__).resolve().parents[2] / "data" / "study5_paper_numbers.json"
_SUFFIX = {
    "k": Decimal(10) ** 3,
    "K": Decimal(10) ** 3,
    "M": Decimal(10) ** 6,
    "B": Decimal(10) ** 9,
    "T": Decimal(10) ** 12,
}
_COLLAPSE_MARKS = {"x", "×"}
MAX_UNCERTAIN_INPUTS = 12

OPS: dict = {}


def parse_printed(text):
    """Parse a number as printed in the paper.

    Parameters
    ----------
    text : str
        Printed form, for example ``".804"``, ``"21.6M"``, ``"1,014"``, ``"-.003"`` or ``"x"``
        (a collapsed run, which has no value).

    Returns
    -------
    value : decimal.Decimal or None
        The number, with a suffix (k, M, B, T) applied; ``None`` for a collapse mark.
    half_unit : decimal.Decimal
        Half a unit of the last printed digit, in the same scale as ``value``.
    """
    s = text.strip().replace(",", "").replace("−", "-")
    if s in _COLLAPSE_MARKS:
        return None, Decimal(0)
    mult = Decimal(1)
    if s[-1] in _SUFFIX:
        mult = _SUFFIX[s[-1]]
        s = s[:-1]
    decimals = len(s.split(".")[1]) if "." in s else 0
    half = Decimal(5) / Decimal(10) ** (decimals + 1) * mult
    return Decimal(s) * mult, half


def tolerance(reported):
    """Half a unit of the last digit of a reported value.

    Parameters
    ----------
    reported : str
        The reported number as printed.

    Returns
    -------
    decimal.Decimal
        The pre-registered tolerance.
    """
    return parse_printed(reported)[1]


def _flatten(items):
    """Yield the leaves of nested lists in order."""
    for item in items:
        if isinstance(item, list):
            yield from _flatten(item)
        else:
            yield item


def _resolve(arg, inputs, override):
    """Replace input identifiers (possibly nested in lists) by their values."""
    if isinstance(arg, list):
        return [_resolve(a, inputs, override) for a in arg]
    if arg in override:
        return override[arg]
    return parse_printed(inputs[arg]["printed"])[0]


def _uncertain(args, inputs):
    """Return the identifiers of the inputs whose printed rounding can move the result."""
    seen = []
    for key in _flatten(args):
        entry = inputs[key]
        if entry.get("exact"):
            continue
        value, half = parse_printed(entry["printed"])
        if value is not None and half > 0 and key not in seen:
            seen.append(key)
    return seen


def op(name):
    """Register a function in ``OPS`` under ``name`` (decorator).

    Parameters
    ----------
    name : str
        Operation name used by the data file.

    Returns
    -------
    callable
        The decorator.
    """

    def register(fn):
        """Store ``fn`` and return it unchanged."""
        OPS[name] = fn
        return fn

    return register


def _nums(args):
    """Flatten arguments and drop collapse marks."""
    return [v for v in _flatten(args) if v is not None]


@op("identity")
def _identity(args, params):
    """Return the first argument unchanged (cross-reference or rounding check)."""
    return args[0]


@op("vector")
def _vector(args, params):
    """Return all arguments as a tuple (several reported values checked at once)."""
    return tuple(_nums(args))


@op("ratio")
def _ratio(args, params):
    """First argument divided by the second."""
    return args[0] / args[1]


@op("ratio_div")
def _ratio_div(args, params):
    """First argument divided by the second and by the third."""
    return args[0] / args[1] / args[2]


@op("mul_div")
def _mul_div(args, params):
    """First argument times the second, divided by the third."""
    return args[0] * args[1] / args[2]


@op("diff")
def _diff(args, params):
    """First argument minus the second."""
    return args[0] - args[1]


@op("diff3")
def _diff3(args, params):
    """First argument minus the second and the third."""
    return args[0] - args[1] - args[2]


@op("sum")
def _sum(args, params):
    """Sum of all arguments."""
    return sum(_nums(args), Decimal(0))


@op("prod")
def _prod(args, params):
    """Product of all arguments."""
    out = Decimal(1)
    for v in _nums(args):
        out *= v
    return out


@op("mean")
def _mean(args, params):
    """Mean of the runs that did not collapse."""
    values = _nums(args)
    return sum(values, Decimal(0)) / len(values)


@op("pct_change")
def _pct_change(args, params):
    """Relative change from the second argument to the first, in percent."""
    return (args[0] / args[1] - 1) * 100


@op("frac_loss")
def _frac_loss(args, params):
    """Loss of the first argument relative to the second, as a fraction of the second."""
    return (args[1] - args[0]) / args[1]


@op("bound2k")
def _bound2k(args, params):
    """Theorem 3 lower bound ``2k(1 - rho)`` for dimension ``k`` and fraction ``rho``."""
    return 2 * args[0] * (1 - args[1])


@op("free_params")
def _free_params(args, params):
    """Free parameters of a ``d_a x d_b`` map with orthonormal rows: ``da*db - db(db+1)/2``."""
    da, db = args
    return da * db - db * (db + 1) / 2


@op("sigma")
def _sigma(args, params):
    """Return the decoder noise matched to a residual cosine ``c``: ``(c^-2 - 1)^(1/2)``."""
    return (1 / (args[0] * args[0]) - 1).sqrt()


@op("cosine_after_noise")
def _cosine_after_noise(args, params):
    """Return the cosine kept after Gaussian noise of relative norm ``sigma``."""
    return 1 / (1 + args[0] * args[0]).sqrt()


@op("sqrt2_times")
def _sqrt2_times(args, params):
    """Square root of two times the argument."""
    return Decimal(2).sqrt() * args[0]


@op("steps")
def _steps(args, params):
    """Optimizer steps with incomplete batches dropped: ``floor(n / batch) * epochs``."""
    return (args[0] // args[1]) * args[2]


@op("sum_ratio")
def _sum_ratio(args, params):
    """Sum of the first list over the sum of the second list."""
    return sum(_nums(args[0]), Decimal(0)) / sum(_nums(args[1]), Decimal(0))


@op("max_abs_dev")
def _max_abs_dev(args, params):
    """Largest absolute deviation of a list from a reference value."""
    return max(abs(v - args[1]) for v in _nums(args[0]))


@op("range")
def _range(args, params):
    """Minimum and maximum of all arguments."""
    values = _nums(args)
    return (min(values), max(values))


@op("sumprod")
def _sumprod(args, params):
    """Sum of products of the pairs given in the first argument."""
    return sum((a * b for a, b in args[0]), Decimal(0))


@op("count")
def _count(args, params):
    """Count the arguments."""
    return Decimal(len(list(_flatten(args))))


@op("count_collapsed")
def _count_collapsed(args, params):
    """Count the collapsed runs among the arguments."""
    return Decimal(sum(v is None for v in _flatten(args)))


def _average_ranks(values):
    """Average ranks (1 = smallest) with ties shared."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [Decimal(0)] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for idx in order[i : j + 1]:
            ranks[idx] = Decimal(i + j + 2) / 2
        i = j + 1
    return ranks


@op("spearman")
def _spearman(args, params):
    """Spearman rank correlation of two equally long lists."""
    rx, ry = _average_ranks(_nums(args[0])), _average_ranks(_nums(args[1]))
    n = len(rx)
    mx, my = sum(rx, Decimal(0)) / n, sum(ry, Decimal(0)) / n
    cov = sum(((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True)), Decimal(0))
    vx = sum(((a - mx) ** 2 for a in rx), Decimal(0))
    vy = sum(((b - my) ** 2 for b in ry), Decimal(0))
    return cov / (vx * vy).sqrt()


def bert_parameters(hidden, layers, intermediate, vocab, positions, pooler):
    """Parameters of a BERT encoder (``transformers.BertModel`` layout).

    Parameters
    ----------
    hidden, layers, intermediate, vocab, positions : int
        Width, depth, feed-forward width, vocabulary size and learned position slots.
    pooler : bool
        Whether the dense pooler on the first token is counted.

    Returns
    -------
    int
        Number of parameters (token types fixed at two, layer norms with scale and shift).
    """
    emb = vocab * hidden + positions * hidden + 2 * hidden + 2 * hidden
    attn = 4 * hidden * hidden + 4 * hidden
    ffn = 2 * hidden * intermediate + intermediate + hidden
    total = emb + layers * (attn + ffn + 4 * hidden)
    return total + (hidden * hidden + hidden if pooler else 0)


def _bert_variants(args):
    """Parameter counts over the conventions the paper leaves open (positions, pooler)."""
    h, n, i, v = (int(x) for x in args)
    return [bert_parameters(h, n, i, v, p, pool) for p in (512, 64) for pool in (True, False)]


@op("bert_parameters")
def _bert_parameters(args, params):
    """Count BERT parameters from ``[hidden, layers, intermediate, vocab]`` (canonical layout)."""
    return Decimal(_bert_variants(args)[0])


def _own_interval(item, inputs):
    """Interval from the item itself rather than from input rounding (convention spread)."""
    if item["op"] == "bert_parameters":
        counts = _bert_variants(_resolve(item["args"], inputs, {}))
        return (Decimal(min(counts)), Decimal(max(counts)))
    return None


@op("ge")
def _ge(args, params):
    """First argument at least the second."""
    return args[0] >= args[1]


@op("gt")
def _gt(args, params):
    """First argument greater than the second."""
    return args[0] > args[1]


@op("ratio_ge")
def _ratio_ge(args, params):
    """Ratio of the first two arguments at least ``params['threshold']``."""
    return args[0] / args[1] >= Decimal(params["threshold"])


@op("ratio_le")
def _ratio_le(args, params):
    """Ratio of the first two arguments at most ``params['threshold']``."""
    return args[0] / args[1] <= Decimal(params["threshold"])


@op("all_equal")
def _all_equal(args, params):
    """Check that each element of the first list equals the matching one of the second."""
    a, b = _nums(args[0]), _nums(args[1])
    return len(a) == len(b) and all(x == y for x, y in zip(a, b, strict=True))


@op("all_gt")
def _all_gt(args, params):
    """Every element of the first list greater than the matching element of the second."""
    a, b = _nums(args[0]), _nums(args[1])
    return len(a) == len(b) and all(x > y for x, y in zip(a, b, strict=True))


@op("all_le")
def _all_le(args, params):
    """Every element of the first list at most the matching element of the second."""
    a, b = _nums(args[0]), _nums(args[1])
    return len(a) == len(b) and all(x <= y for x, y in zip(a, b, strict=True))


@op("all_le_const")
def _all_le_const(args, params):
    """Every argument at most ``params['limit']``."""
    return all(v <= Decimal(params["limit"]) for v in _nums(args))


@op("within")
def _within(args, params):
    """Every argument inside ``[params['low'], params['high']]``."""
    lo, hi = Decimal(params["low"]), Decimal(params["high"])
    return all(lo <= v <= hi for v in _nums(args))


@op("ordered_asc")
def _ordered_asc(args, params):
    """Arguments strictly increasing."""
    v = _nums(args)
    return all(a < b for a, b in zip(v, v[1:], strict=False))


@op("ordered_desc")
def _ordered_desc(args, params):
    """Arguments strictly decreasing."""
    v = _nums(args)
    return all(a > b for a, b in zip(v, v[1:], strict=False))


@op("peak_then_drop")
def _peak_then_drop(args, params):
    """Arguments rise strictly to index ``params['peak']`` and then fall strictly."""
    v, k = _nums(args), int(params["peak"])
    up = all(a < b for a, b in zip(v[: k + 1], v[1 : k + 1], strict=False))
    down = all(a > b for a, b in zip(v[k:], v[k + 1 :], strict=False))
    return up and down


@op("dominates")
def _dominates(args, params):
    """Check that the first list is above every other list at every position."""
    first = _nums(args[0])
    return all(
        len(first) == len(other) and all(x > y for x, y in zip(first, other, strict=True))
        for other in (_nums(rest) for rest in args[1:])
    )


def _format(value):
    """Plain decimal text without trailing zeros."""
    text = f"{value:.10f}".rstrip("0").rstrip(".")
    return "0" if text in {"-0", ""} else text


def _scale(result, params):
    """Apply ``params['scale']`` (for example 100 for percent) to a numeric result."""
    if "scale" not in params or isinstance(result, bool):
        return result
    factor = Decimal(params["scale"])
    if isinstance(result, tuple):
        return tuple(v * factor for v in result)
    return result * factor


def _evaluate(item, inputs, override):
    """Evaluate one item with some inputs overridden."""
    fn = OPS[item["op"]]
    args = _resolve(item["args"], inputs, override)
    return _scale(fn(args, item.get("params", {})), item.get("params", {}))


def _components(result):
    """View a numeric result as a tuple of components."""
    return result if isinstance(result, tuple) else (result,)


def _interval(item, inputs):
    """Interval of the result when every printed input moves within its rounding interval."""
    own = _own_interval(item, inputs)
    if own is not None:
        return [own]
    ids = _uncertain(item["args"], inputs)
    if len(ids) > MAX_UNCERTAIN_INPUTS:
        raise ValueError(f"{item['id']}: too many uncertain inputs ({len(ids)})")
    halves = {k: parse_printed(inputs[k]["printed"]) for k in ids}
    outcomes = []
    for signs in product((-1, 1), repeat=len(ids)):
        override = {k: halves[k][0] + s * halves[k][1] for k, s in zip(ids, signs, strict=True)}
        outcomes.append(_evaluate(item, inputs, override))
    if isinstance(outcomes[0], bool):
        return outcomes
    cols = list(zip(*(_components(o) for o in outcomes), strict=True))
    return [(min(c), max(c)) for c in cols]


def _input_records(item, inputs):
    """List the inputs used by an item, as printed, with their locations."""
    out = []
    for key in dict.fromkeys(_flatten(item["args"])):
        entry = {"id": key, "printed": inputs[key]["printed"], "location": inputs[key]["location"]}
        if inputs[key].get("unprinted"):
            entry["unprinted"] = True
        out.append(entry)
    return out


def _judge_numeric(item, result, inputs):
    """Compare a numeric result with the reported value(s) and build the verdict fields."""
    reported = item["reported"]
    reported = reported if isinstance(reported, list) else [reported]
    comps = _components(result)
    if len(comps) != len(reported):
        raise ValueError(f"{item['id']}: {len(comps)} results for {len(reported)} reported")
    tols = [tolerance(r) for r in reported]
    reps = [parse_printed(r)[0] for r in reported]
    diffs = [abs(c - r) for c, r in zip(comps, reps, strict=True)]
    ok = all(d <= t for d, t in zip(diffs, tols, strict=True))
    interval = None if ok else _interval(item, inputs)
    reach = None
    if interval is not None:
        reach = all(
            lo <= r + t and hi >= r - t for (lo, hi), r, t in zip(interval, reps, tols, strict=True)
        )
    lenient = None
    if (
        len(reported) == 1
        and reported[0].isdigit()
        and len(reported[0]) > 1
        and reported[0][-1] == "0"
    ):
        lenient = diffs[0] <= Decimal(5)
    scalar = len(reported) == 1
    return {
        "reported": reported[0] if scalar else reported,
        "tolerance": _format(tols[0]) if scalar else [_format(t) for t in tols],
        "recomputed": _format(comps[0]) if scalar else [_format(c) for c in comps],
        "abs_diff": _format(diffs[0]) if scalar else [_format(d) for d in diffs],
        "verdict": "match" if ok else "divergence",
        "rounding_explained": reach,
        "interval": None
        if interval is None
        else (
            [_format(interval[0][0]), _format(interval[0][1])]
            if scalar
            else [[_format(lo), _format(hi)] for lo, hi in interval]
        ),
        "lenient_match": lenient,
    }


def evaluate_item(item, inputs):
    """Recompute one item and judge it against its reported value.

    Parameters
    ----------
    item : dict
        An entry of ``items`` in the data file.
    inputs : dict
        The ``inputs`` table of the data file.

    Returns
    -------
    dict
        Record with location, quotation, formula, inputs, recomputed value, tolerance,
        verdict and rounding information.
    """
    record = {
        "id": item["id"],
        "location": item["location"],
        "quote": item["quote"],
        "kind": item["kind"],
        "formula": item["formula"],
        "note": item.get("note", ""),
    }
    if item["op"] is None:
        record.update(
            {
                "verdict": "not_recomputable",
                "reason": item["reason"],
                "inputs": [],
                "reported": item.get("reported"),
            }
        )
        return record
    with localcontext() as ctx:
        ctx.prec = PRECISION
        result = _evaluate(item, inputs, {})
        record["inputs"] = _input_records(item, inputs)
        record["unprinted_inputs"] = [r["id"] for r in record["inputs"] if r.get("unprinted")]
        if isinstance(result, bool):
            record.update(
                {
                    "reported": item.get("reported", "claim holds"),
                    "recomputed": result,
                    "verdict": "match" if result else "divergence",
                    "rounding_explained": None if result else any(_interval(item, inputs)),
                }
            )
        else:
            record.update(_judge_numeric(item, result, inputs))
    return record


def summarize(records):
    """Count verdicts.

    Parameters
    ----------
    records : list of dict
        Output of ``evaluate_item`` for every item.

    Returns
    -------
    dict
        Counts of items, matches (and how many rest on an input the paper does not print,
        flagged ``unprinted`` in the data), divergences (split by whether input rounding
        explains them) and items that cannot be recomputed.
    """
    div = [r for r in records if r["verdict"] == "divergence"]
    return {
        "items": len(records),
        "recomputable": sum(r["verdict"] != "not_recomputable" for r in records),
        "match": sum(r["verdict"] == "match" for r in records),
        "match_using_unprinted_inputs": sum(
            r["verdict"] == "match" and bool(r.get("unprinted_inputs")) for r in records
        ),
        "divergence": len(div),
        "divergence_rounding_explained": sum(bool(r["rounding_explained"]) for r in div),
        "divergence_not_explained": sum(not r["rounding_explained"] for r in div),
        "not_recomputable": sum(r["verdict"] == "not_recomputable" for r in records),
    }


def run(path=DEFAULT_DATA):
    """Recompute every item of the data file.

    Parameters
    ----------
    path : pathlib.Path or str, optional
        Location of ``study5_paper_numbers.json``.

    Returns
    -------
    dict
        ``paper``, ``rule``, ``data_sha256``, ``summary``, ``items`` and
        ``primary_not_recomputable``.
    """
    raw = Path(path).read_bytes()
    data = json.loads(raw)
    records = [evaluate_item(item, data["inputs"]) for item in data["items"]]
    return {
        "paper": data["paper"],
        "rule": data["rule"],
        "data_sha256": hashlib.sha256(raw).hexdigest(),
        "summary": summarize(records),
        "items": records,
        "primary_not_recomputable": data["primary_not_recomputable"],
    }
