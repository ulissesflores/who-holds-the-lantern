# Amendment 4 to the pre-registration — 2026-12-19 (America/Sao_Paulo)

Earlier amendments live in their own files, whose stamped hashes must not change, so this amendment has its own
file. Its SHA-256 is timestamped.

**Results that existed when this was written.** The registered part of Study 4 is complete: six text runs (good-view
JEPA and next-token prediction, seeds 0, 1 and 2), all at step 22,600, none collapsed, none resumed, no replacement,
and the decision computed by `scripts/study4_decide.py` (`output/study4/decision.json`). The secondary image JEPA of
Study 4 enters no decision rule, so the change below cannot alter any registered verdict.

## 4.1 What changes

The secondary, descriptive image JEPA of Study 4 (`--modality image`, seed 0) is not run. Study 4 reports the text
arms against frozen DINOv2 ViT-B/14 only, as its primary design already did.

## 4.2 Why

The registered text allows the image JEPA "only if the compute ceiling allows" (150 Colab compute units) and names
it as the first arm to drop. Spending recorded so far:

| Item | Compute units |
| --- | --- |
| First pilot attempt, lost to a runtime recycle before it ran | 12.13 |
| Pilot (timing and [SEP] check) | 2.12 |
| Registered run: six trainings, test-set stage and idle time until the runtime was released | 109.48 |
| **Total** | **123.73** |

That leaves 26.27 units. One text JEPA run took about 2 h of training (about 20.6 units at the 9.59 units per hour
of an A100 runtime). The image JEPA has no pilot measurement; its cost plus a pilot to measure it cannot be shown to
fit the remaining units with any margin, and the ceiling is not raised. The remaining units are kept unspent.

## 4.3 Execution record of the registered run

The registered run used `colab/study4_replication.ipynb` at the SHA-256 recorded before the run. The copy that ran
differs from it only in the three values the notebook marks as operator-editable in its first code cell:
`MODE = "registered"`, `CONFIRM_REGISTERED_RUN = True` and `UNITS_PER_HOUR = 9.59`.
