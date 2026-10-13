# Knowledge base

Every problem met in this project, how it was diagnosed, and how it was fixed.
**Check here before diagnosing anything** — most failures have happened before.

Each entry: **Symptom → Cause → Fix → Where → Evidence.**

| File | Covers |
|---|---|
| **[MISTAKES_AND_LESSONS.md](MISTAKES_AND_LESSONS.md)** | **Read first: every mistake so far (analysis and field) and the rule that prevents it** |
| [simulator.md](simulator.md) | Unreal / Cesium / AirSim behaviour: throttling, clocks, falling through the world, sleeping physics, crashes |
| [capture.md](capture.md) | Drone, Husky driving, placement, loggers, gates |
| [data_pipeline.md](data_pipeline.md) | Import, IMU derivation, labels, patches, dataset building |
| [evaluation.md](evaluation.md) | Cross-validation, statistics, what the results mean |
| [tooling.md](tooling.md) | Shell / process pitfalls that recur |
| [paper_methodology_audit_20261012.md](paper_methodology_audit_20261012.md) | Paper ≤5 m selection, BEV comparisons, window deviations and raw-image endpoint inconsistency |
| [jackal_patch_repair_20261012.md](jackal_patch_repair_20261012.md) | Implemented interval/image-centre repair, paired GPU scale/BEV study and coverage limits |
| [WHAT_WHY_HOW_2026-09-24.md](WHAT_WHY_HOW_2026-09-24.md) | Researcher record: what happened, why, how found, fix, evidence |

Older, presentation-oriented defect record (2026-09-21 to 09-23):
[`docs/status/PROBLEM_SOLUTION_LOG.md`](../status/PROBLEM_SOLUTION_LOG.md).

## Where outputs go (repo structure)

| Output | Folder |
|---|---|
| Raw captures, session logs | `experiments/<stamp>_<tag>_capture/`, `experiments/<session>_session/` |
| Datasets | `datasets/` (2026-09-24 datasets were built under `results/` by mistake — see below) |
| Evaluations, write-ups | `results/<date>_<name>/` with a `RESULTS.md` |
| Model weights | `models/` |
| Plans | `docs/plans/` |

Datasets built under `results/` on 2026-09-24 (kept there; moving them would
break absolute manifest paths): `results/20260924_cesium10_dataset`,
`results/20260924_round2_dataset`, `results/20260924_round2_dataset_by_area`.

- [Software safety hardening](software_safety_hardening.md): canonical route feasibility, unknown/endpoints,
  writer protection, split/target validation, registration export, energy validity and model provenance;
  fail-first evidence and 455-test offline result (2026-10-11).
- [Paper-style figures](paper_style_figures_20261012.md): simulation versus real Jackal plots and imagery, source provenance and interpretation limits.
