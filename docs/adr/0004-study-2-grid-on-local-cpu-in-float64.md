# 0004. The Study 2 grid runs on a local CPU in float64 (Amendment 3)

- Status: accepted
- Date: 2026-12-15
- Deciders: Carlos Ulisses Flores

## Context and problem statement

Amendment 2.5 placed the registered grid (288 cells of 20 encoder pairs) on a hosted GPU in float64. A pilot measured the seconds per pair: Tesla T4 73.1 (about 117 hours for the grid); A100-SXM4-40GB 10.2 after warm-up (about 16 hours and about 156 compute units, above the budget of the whole project); one CPU thread 28.2, and the same with ten threads; twelve single-threaded processes together about 4.2 seconds per pair, about 6 to 8 hours for the grid.

## Considered options

- Hosted T4 GPU.
- Hosted A100 GPU.
- One multi-threaded CPU process.
- N single-threaded CPU processes (N = 12), float64.

## Decision outcome

Option 4. `scripts/study2_grid_parallel.py` runs shard I of N, taking the cells whose index in the full grid is I modulo N, so each cell keeps the evaluation seed 7000 + index of Amendment 2.3 whatever N is. The recipe, seeds and decision rules do not change. The run happens once, from the bundled code; each cell is written atomically.

## Consequences

Good: the run is bit-reproducible on a CPU and does not need a GPU or a paid runtime (Amendment 3.3: random streams are device-specific). Bad: the notebook `colab/study2_grid.ipynb` stays in the repository as a registered execution path that was not used for the registered results; bit-reproducibility was not tested across machines or linear-algebra libraries.

## More information

`data/PREREGISTRATION-AMENDMENT-3.md`, `data/PREREGISTRATION-AMENDMENT-2.md` (2.5), `scripts/study2_grid_parallel.py`, `colab/study2_grid.ipynb`, `output/study2/`.
