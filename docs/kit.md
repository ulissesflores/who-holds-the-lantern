# Caption census kit

A small tool to run the caption census (Study 7) on your own paired data. Status: released
with the paper, post hoc; it is **not** a registered study, and no claim in the paper rests on
runs of this kit.

## What it measures, in plain words

You have items (images, documents, speakers) and several views of each (five captions,
augmentations, paraphrases), embedded by one or more encoders. The census asks four things
about the features you give it:

1. How well can one view be predicted linearly from another view of the same item, direction
   by direction? That is the **restricted spectrum**: a list of correlations, strongest first.
2. Are the strongest k directions **stable**? Find them on a random half of the items, find
   them again on the other half, and check that the two subspaces coincide (C2).
3. Is the strongest end of the spectrum **close to perfect** (C3)?
4. Do **different encoders** give the same item-level representation (C4)?

Everything is a statement about the linear span of the features you supply, nothing more.

## The math

Centre the features. Let `S` be the covariance of all views and `P` the mean of the
symmetrised same-item cross-products `(f_a f_b^T + f_b f_a^T) / 2` (features `f` of views a and b) over the
`m(m-1)/2` unordered view pairs of each item. The generalized eigenproblem

    P w = rho (S + eps I) w,   eps = 1e-6 * trace(S) / d

gives directions `w_i` and pair correlations `rho_1 >= rho_2 >= ...` (the in-sample
spectrum). To remove the optimistic bias of fitting and evaluating on the same items, the
items are split at random into halves (`--splits` times); directions fitted on one half are
scored on the other (`rho_tilde`, cross-fitted, median reported). Split-half **R** is the
orthogonal-Procrustes residual (0 = same subspace up to rotation, near 1 = unrelated) between
the two halves' top-k representations of every item; the largest principal angle is reported
alongside. The null re-pairs views with a random single-cycle permutation of the items and
repeats the same measurement. A bootstrap over items gives a percentile interval for the
in-sample `rho_k`. Across maps, R is measured between their whitened top-k item
representations, against a chance reference (the same representation with items permuted).

The implementation is `lantern.study7`, unchanged and called with `views_per_item` in place of
five captions; `lantern/kit.py` only validates, wires and formats.

## Input layout

One `.npy` per map, float array of shape `(n_items * views_per_item, d)`, **item-major**: all
views of item 0, then all views of item 1, and so on. Every map has the same number of rows
and every item the same number of views (at least 2). `d` may differ between maps.

```python
import numpy as np

# embeddings[i][j] = vector of view j of item i
emb = np.stack([np.stack(views) for views in embeddings])  # (n_items, m, d)
np.save("map_a.npy", emb.reshape(-1, emb.shape[-1]).astype(np.float32))
```

Requirements checked with clear errors: equal rows across maps, rows divisible by
`views_per_item`, `views_per_item >= 2`, finite values, and for every `k` more features than
`k` and more than `k + 1` items in each split half (so at least `2k + 4` items).

## Run it

```bash
python scripts/lantern_census.py --map a=a.npy --map b=b.npy --views-per-item 4 \
    --k 16 --k 32 --splits 20 --boot 200 --seed 0 --out report.json --markdown report.md
```

Defaults: `--k 32 --k 128`, 20 splits, 200 bootstrap resamples. No network, no model loading.
From Python: `lantern.kit.census(maps, views_per_item, ks, n_splits, n_boot, seed)` and
`lantern.kit.report_markdown(result)`. `seed=0` reproduces the Study 7 estimator exactly; any
other seed applies one random permutation of the items (the same for all maps) before the
estimator runs, which changes the split halves and the bootstrap draws.

## Reading the labels

| Label | Meaning | Does not mean |
|---|---|---|
| identified (C2) | split-half R <= 0.05 and below the null's 5th percentile: the top-k subspace is recovered on both halves | the directions are interpretable, or nothing better exists outside your features |
| weakly identified | R between 0.05 and 0.20 (or small but not below the null) | a stable subspace |
| not identified | R >= 0.20, or not below the null | that the item signal is absent; only that k is too large for this sample |
| faithful end (C3) | cross-fitted rho at rank k above 0.9 | the same holds for richer features |
| lower bound | rho at rank k at most 0.9 | the true signal is weak: richer features could reach more |
| encoder-independent (C4) | cross-map R <= 0.05: one map is (nearly) a rotation or linear function of the other at this k | the encoders are the same model |
| encoder-dependent | R >= 0.20 and strictly below both chance references | how much structure they share: unrelated maps sit at chance and may land here or in mixed |
| mixed | anything else | agreement or disagreement |

The one-line summary (`the captions decide`, `the encoder decides`, `mixed`) is taken at the
smallest k and applies only when every pair carries the same C4 label.

## Limitations

- Every number is a **lower bound** on the span of the features you gave it: a richer encoder
  or more features can only raise rho. A low rho certifies nothing about the underlying item
  signal.
- The head is **linear**; nonlinear dependence between views is not measured.
- Every item has the **same number of views**; unequal designs must be trimmed or padded.
- The permuted-pairs null is **weak** (it preserves the marginal covariance, so R under the
  null is large for almost any data): the fixed thresholds (0.05, 0.20, 0.9) carry the
  decision, not the null.
- The bootstrap interval is a percentile interval on the in-sample `rho_k`, which is biased
  upwards by duplicated items; it need not contain the in-sample value and is not an interval
  for the cross-fitted `rho`.
- Thresholds were set for the paper's design (29,000 items, five captions, k = 32 and 128).
  At other sample sizes they are defaults, not calibrated tests.
- Post hoc, unregistered, released with the paper; treat results as descriptive.

## Worked example (synthetic)

Three maps over 600 items with 4 views each: `a` has four planted item factors plus view
noise, `b` is an invertible linear transform of `a`, `c` has an unrelated planted signal.

```python
import numpy as np

rng = np.random.default_rng(0)
n_items, views, d = 600, 4, 48
latent = rng.normal(size=(n_items, 4))
signal = 3.0 * latent @ rng.normal(size=(4, d))
a = np.repeat(signal, views, axis=0) + rng.normal(size=(n_items * views, d))
b = a @ rng.normal(size=(d, d))
c = np.repeat(3.0 * rng.normal(size=(n_items, 4)) @ rng.normal(size=(4, d)), views, axis=0)
c += rng.normal(size=(n_items * views, d))
np.save("a.npy", a)
np.save("b.npy", b)
np.save("c.npy", c)
```

```bash
python scripts/lantern_census.py --map a=a.npy --map b=b.npy --map c=c.npy \
    --views-per-item 4 --k 4 --k 16 --splits 10 --boot 50 --markdown report.md
```

Excerpt of the produced `report.md` (run with this exact code):

```text
## Map `a`

| k | C2 | C3 | rho (cross-fitted) | rho (in-sample, 95% CI) | R (median) | R null (5th pct) | max angle (deg) |
|---|----|----|-----|-----|-----|-----|-----|
| 4 | identified | faithful end | 0.996 | 0.996 (0.996, 0.997) | 3.22e-05 | 0.482 | 0.56 |
| 16 | not identified | lower bound | -0.00996 | 0.0512 (0.0599, 0.0831) | 0.346 | 0.445 | 88.3 |

## Agreement between maps

| k | pair | R | chance (a, b) | C4 |
|---|------|---|---------------|----|
| 4 | a vs b | 5.48e-08 | 0.94, 0.94 | encoder-independent |
| 4 | a vs c | 0.918 | 0.94, 0.929 | encoder-dependent |
| 4 | b vs c | 0.918 | 0.94, 0.929 | encoder-dependent |
```

Reading it: with four planted factors, k = 4 is identified and reaches the faithful end,
while k = 16 asks for more directions than exist and is not identified. `b` carries the same
information as `a` (encoder-independent). `c` does not agree with `a`: its R sits at chance
level (0.918 against 0.94), which the rule labels encoder-dependent, as the table above
warns.
