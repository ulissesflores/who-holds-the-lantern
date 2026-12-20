# Amendment 3 to the pre-registration — 2026-12-15 (America/Sao_Paulo)

Amendments 1 and 2 live in `data/PREREGISTRATION-AMENDMENTS.md` and `data/PREREGISTRATION-AMENDMENT-2.md`, whose
stamped hashes must not change, so this amendment has its own file. Its SHA-256 is timestamped before any registered
cell runs.

**Results that existed when this was written.** No registered cell of Study 2 had been run. The only new results
since Amendment 2 are timings of one off-grid cell (|Z| = 12, k = 5, class kernel, shared arm, MLP, σ = 0.1, pair
seeds 100-101), which carry no information about any registered prediction.

## 3.1 Why

Amendment 2.5 placed the registered run on a hosted GPU in float64. A pilot measured seconds per pair: Tesla T4,
73.1 (GPU fully busy, about 117 h for the grid); A100-SXM4-40GB, 10.2 after warm-up (about 16 h, about 156 compute
units, above the budget set for the whole project); one CPU thread of the author's computer, 28.2, the same with ten
threads. Twelve single-threaded processes run together gave a throughput of about 4.2 s per pair (about 6-8 h for
the grid). The device does not enter any prediction or threshold.

## 3.2 Execution

The registered grid runs on the CPU of a single local computer, in float64, as N single-threaded processes
(`scripts/study2_grid_parallel.py`, N = 12). Process I runs the cells whose index in the full grid is I modulo N.
The index, and therefore the evaluation seed 7000 + index of Amendment 2.3, is the cell's position in the full grid
whatever N is. Everything else in Amendment 2.5 stands: the run happens once, from code whose hash is recorded in the
research trail before the run; each cell is written atomically; after an interruption the run resumes with the
cells that have no result file; no cell is rerun. Device, library versions and wall time are recorded per cell.

## 3.3 Reproducibility note

Random streams are device-specific, so the registered results are bit-reproducible on CPU and not on a GPU. This is
the reverse of what Amendment 2 implied, and it makes the registered run reproducible on any computer without a GPU.
