# validation/ — tests and capture wrappers for the simulated power signal

**SIMULATION ONLY.** This folder holds the pre-registered tests of `../VALIDATION_PLAN.md`: does a simulated Husky
power signal reflect physics rather than the controller? Nothing here has been run against the simulator yet. The
power logger (stage 2) does not exist yet, and the wrappers refuse to drive until it does.

| File | What it does | Interpreter | Talks to the simulator? |
|---|---|---|---|
| `analyze_power_validation.py` | The tests T0–T7, the gates and the decision rule. The input interface (`Husky1/power.txt`, `power_info.json`) is in its docstring. It refuses fixture data unless `--allow-fixture` is given | any with numpy | no |
| `make_fixture.py` | Writes **synthetic, labelled** fixture captures (5 variants), only to test the analysis | any with numpy | no |
| `fixture_reports/` | Output of `run_analysis.sh --selftest`, stamped FIXTURE. Not results | — | — |
| `find_slopes.py` | Finds uniform, obstacle-free slopes in the existing survey depth, with a cross-check against other surveys | P (`python3`) | no |
| `slope_sites/` | `SLOPE_CANDIDATES.md`, `slope_candidates.json` | — | — |
| `make_plans.py` | Writes `plans/` (slope paths, flat lanes, circles, an empty bare-ground layout) | any | no |
| `common.sh` | Helpers for the wrappers: dry run, preflight refusals, IMU-rate wait, manifest | bash | only with `--go` |
| `session1_bare.sh` | Session 1 (bare ground, 29 drives) | bash → H | **yes, with `--go`** |
| `session2_track.sh D\|C` | Track D (20 drives) / Track C (6), rebuilt from their records | bash → H | **yes, with `--go`** |
| `run_analysis.sh` | `OUT MANIFEST…` runs the tests; `--selftest` runs the fixtures | bash | no |

How to use, in order (only one agent may drive the simulator):
1. Read the runtime parameters (route B, plan §6) and fix the primary throttle.
2. `session1_bare.sh` (dry run). Then `session1_bare.sh --go`.
3. `session2_track.sh D --go`, then `session2_track.sh C --go`.
4. `run_analysis.sh results/<date>_power_validation runs/*/manifest.jsonl`.

Captures go to `experiments/`. Manifests and session logs go to `validation/runs/`. Reports go to the `OUT` folder
under `results/`.
