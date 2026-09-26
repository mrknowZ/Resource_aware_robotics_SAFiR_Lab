# Research programme — a real simulated positive control, then the backbone comparison

**Created:** 2026-09-26 · **Supersedes:** `SIM_VALIDATION_PLAN_2026-09-26.md` (its premise failed: the RA01 "gravel"
was a far-distance rendering effect) · **Progress:** `docs/plans/POSITIVE_CONTROL_PROGRESS.md` (the auto-resume
job reads it) · **Mode:** autonomous (user, 2026-09-26: "work all night … without taking approval again and
again"). Simulation only; Research Integrity rules in `AGENTS.md` bind every agent.

## Research question
When terrain roughness is **both physically present (collision geometry) and visible from the drone's capture
height (20 m)**, does the pipeline (IMU label → aerial patch → model) learn to predict vibration from the image?
How do ResNet18, DINOv2 and DINOv3 compare with a constant, a colour baseline and a surface-type oracle?

Every earlier simulated result was null: on Cesium the vibration did not follow appearance; on Rural Australia the
dirt was smooth and the rough road section looked like the smooth one. Before we can blame the models or the
simulator, we need a case where a signal certainly exists.

## Hypotheses and how each is tested
| | Hypothesis | Test | Pass |
|---|---|---|---|
| H1 | runtime-spawned rock/gravel meshes have collision the Husky feels | single-object drive-over (z bump, IMU spike) | clear, repeatable response |
| H2 | strips of different treatment give distinct vibration | ≥ 3 runs per strip | Mz(rough) / Mz(smooth) ≥ 3 in every run; Husky never stuck |
| H3 | strips are visibly distinct at 20 m AGL | capture-height frames + simple image statistics per strip | separable (e.g. colour/texture stats differ beyond within-strip spread) |
| H4 | surface type predicts Mz | surface-type oracle vs constant, leave-one-run-out, cluster bootstrap | CI of RMSE difference excludes 0 |
| H5 | image models learn it | constant, colour ridge, ResNet18, DINOv2, DINOv3 (`loro_cv.py`) + bootstrap | report as found; compare backbones only if H4 passes |

| H6 | models read the roughness itself, not soil colour, position or speed | train on track seed 0; test on a **new realisation**: seed 1 with the **strip order permuted** (coarse rock on the redder soil where fine gravel was), same site | transfer RMSE vs constant and vs within-track LORO; oracle as reference |

**Confounds found in the seed-0 track (2026-09-26, sim agent):** the fine-gravel strip lies on naturally redder
soil (colour confound); lanes are 1 m apart with 5 m patches, so leave-one-run-out has spatial leakage; northbound
runs were faster on the smooth strip. H6 is the control for all three.

**Stop rules:**
- If H1 fails, try spawned *Blueprints*, simple-collision variants, or a different scale. If all of those fail,
  report it and switch to editing a map copy.
- If H2 or H3 fail, redesign the strips; do not capture a dataset on an invalid track.
- H5 is read only if H4 passes.

## Workstreams (agents; only ONE may drive the simulator)
| ID | Agent (model) | Does | Writes |
|---|---|---|---|
| S | sim-engineer (**Opus 5.5**) — exclusive simulator | H1–H3: spawn tests, `scripts/build_test_track.py`, track layout, calibration, then ≥ 12 valid capture runs across the strips | `scripts/build_test_track.py`, `experiments/…`, `results/20260926_test_track/` |
| P | pipeline-builder (**Sonnet 5**) | turns captures + layout into dataset → per-sample surface labels → oracle → models → bootstrap, as one script; dry-run on existing data | `scripts/positive_control_pipeline.py`, `results/20260926_pipeline_dryrun/` |
| R | real-data prep (**Haiku 4.5**) | readiness checklist for the colleague's data, the paper's dataset and a Jackal field session | `docs/plans/REAL_DATA_READINESS_CHECKLIST.md` |
| E | evaluator (**Opus 5.5**) — after S and P | runs P's pipeline on S's captures; H4/H5; RESULTS.md with integrity checks | `datasets/20260926_positive_control/`, `results/20260926_positive_control_eval/` |
| main | orchestrator (Opus 5.5) | reviews, integrates, knowledge base, commits and pushes, progress file | — |

### Interface between S and P (fixed)
`results/20260926_test_track/layout.json`:
```json
{"frame": "AirSim NED of the current session (origin = PlayerStart on RA01; Husky spawn = (0,0))",
 "map": "/Game/RuralAustralia/Maps/RuralAustralia_Example_01", "seed": 0,
 "strips": [{"name": "S1", "surface": "smooth|fine_gravel|coarse_rock|...",
             "polygon_ne_m": [[n, e], [n, e], [n, e], [n, e]], "objects": 0}]}
```
Each capture folder lists which strips its route crosses (`route.json`: start, heading, length). A sample's surface
label is the strip that contains its patch centre (NE), or `none` / `boundary` when within 1 m of a strip edge.

## Fixed capture settings
UE 5.4 standalone (`rae sim start --ue 54 --map /Game/RuralAustralia/Maps/RuralAustralia_Example_01`); drone
**20 m AGL**, 4 m lead, auto-station; 0.9 m/s; straight routes with the Husky turned to the heading first; label band
1–15 Hz; dataset 5 m patches, clearance 5 m, height band from each capture; label Welch default (`compute_mz`).

## Integrity
- Spawned objects are simulation props. Report every result as a **simulation positive control**, never as
  evidence about real terrain or real robots.
- No fabricated or hand-edited data. Failed runs are kept and marked INVALID.
- Every number in a RESULTS.md must come from a file an agent produced and checked.
