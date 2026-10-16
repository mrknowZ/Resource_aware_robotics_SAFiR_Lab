# Repository organization and status — 2026-10-16

## Scope and preservation

Starting HEAD: `fecd0ba1`. Structural inspection read 318 first-party source paths in
46 folders, parsed Python, and indexed module descriptions, top-level symbols and imports.
See [SOURCE_INDEX.md](SOURCE_INDEX.md) and [directory guide](../STRUCTURE.md).
This is not a claim that every source line or experimental result has been independently
validated. Historical scripts under datasets/results, vendor environments and quarantine
are outside the active-source index and remain intact.

Moved two standalone tools byte-for-byte to `scripts/monitoring/` and `scripts/media/`,
leaving compatibility symlinks at the original paths. Added `scripts/maintenance/` and
`rae structure [--write|--check]`; documented previously undocumented source subfolders.
Other source paths remain stable because imports, `__file__` root calculations and
historical manifests depend on them. No deletion, data rewriting, retraining or motion.

Pre-existing changes are outside this change set: modified supervisor-flow SVG,
missing `log/latest` and `log/latest_version-check`, untracked `.github/`, many captures,
weights and generated result assets. The missing links predate this session. No push.

## Current project status

| Milestone | Locally inspected evidence | Remaining gate |
|---|---|---|
| R0 aerial prior | Existing model/cost-map code and recorded studies | No validated terrain capability or backbone ranking; independent-site limits remain |
| R1 monitoring | `scripts/monitoring/resource_logger.py`; parser/output-protection tests | Full mission-level resource validation and ROS integration |
| R2 map / area | `ml/exploration/world.py`, `ml/trajectory/geometry.py` | Explorer visibility is a ray-cast approximation; actual local-sensor map integration/coverage validation |
| R3 frontier / B1 | `frontier.py`, `planner.py`, `explorer.py`; tests | End-to-end exploration acceptance beyond the recorded limited simulation |
| R4 terrain utility | B3 static water, slope and obstacle gate | B2/local traversability absent from inspected explorer; independent risk validation |
| R5 resource utility | B4 time/energy/vibration score, reserve and online correction | `decide()` defines a compute weight but does not use it in the score; degraded modes not established; energy remains modelled |
| R6 ablation | 48 existing offline grid missions, B1/B3/B4 | Complete B0–B4 live HERCULES evaluation; separate reserve effect from utility |
| R7 Jackal | Prior field studies exist | No new field validation in this audit; simulated Husky evidence is not Jackal evidence |

The old code map/status said exploration had not started. This was documentation drift:
source and October 15 results were added after the October 13/14 summaries. Current
summaries are corrected, with older dated entries retained as history.

## Evidence checked this session

- `results/20261015_explorer/missions.csv` inspected directly: 48 records, 16 per
  policy. Return within allowance: B1 4/16, B3 4/16, B4 16/16. Water-entry missions:
  B1 11/16, B3 0/16, B4 0/16. Recount:
  `results/20261016_repository_audit/mission_check.json`. These are **offline grid
  outcomes with modelled energy**, not live drives or independently replayed results.
- Source documents visibility as ray casting and online-learning energy as a battery
  model applied to driven motion. No absolute battery-energy validation claimed.
- 32 existing resource logger, exploration and energy tests passed; log:
  `results/20261016_repository_audit/tests.txt`. Unit tests are fixture evidence.
- Read-only simulator snapshot: Lake_Showcase running, RPC responding, Husky speed
  approximately zero, drone hovering. `results/20261016_repository_audit/sim_status.json`.
  Simulator left running. Process scan found no active explorer/logger/recorder/route
  session at that instant; scheduled jobs were not inspected.
- Source index, compatibility, preservation, shell syntax and Graphify checks are
  recorded under `results/20261016_repository_audit/`.

## Next gate

Resolve the milestone gaps against the plan before claiming R1–R6 complete. First
validate discovered area against actual LiDAR observations and explicitly decide how
compute cost/degraded modes enter B4. Keep measured Jackal power separate from modelled
Husky energy. No scientific algorithm was changed as part of this organization task.

Graph rebuild preservation: 16 omitted old cache/wiki artifacts were restored from the rebuild backup and labelled in `graphify-out/PRESERVED_HISTORY.md`. All 10,158 previously existing tracked regular-file paths remain readable. The two relocated tools are byte-identical and both old/new CLI help paths pass. Existing SVG whitespace warnings are unrelated and left untouched.
