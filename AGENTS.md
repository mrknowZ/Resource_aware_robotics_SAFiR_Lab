# UAV-Assisted Terrain Awareness with DINO Features

## Start here (every person and agent)

0. **`docs/HANDOFF.md`** — where the last session left off: what is verified,
   what is open, the next gate.
1. **`docs/CODEBASE_MAP.md`** — the pipeline, which scripts are current and which
   are legacy traps, where outputs go, how to use Graphify. Every script is indexed
   in `scripts/README.md`; every folder has a README; captures and results are
   indexed in `experiments/INDEX.md` and `results/INDEX.md` (`rae index` regenerates).
   The user runs everyday tasks with `rae` (`docs/USER_GUIDE.md`) — prefer extending
   it over one-off commands. Repository audit and open clean-up decisions:
   `docs/audit/`.
2. **`docs/knowledge_base/`** — every problem already solved (symptom → cause →
   fix → where → evidence). **Check it before diagnosing anything.**
   Start with `docs/knowledge_base/MISTAKES_AND_LESSONS.md`: past mistakes and the
   rule that prevents each.
3. **Graphify** (`graphify-out/COMPASS.md`, `graph.compact.txt`) — navigate the
   code; rules in "Graphify and Git Workflow" below.
4. **Multiple agents:** roles in `.claude/agents/`, rules for parallel work in
   `docs/agents/MULTI_AGENT_PLAYBOOK.md`. Only one agent may drive the simulator.

Standing rules from the user:
- **Log every discovery or fix** in `docs/knowledge_base/` in the same session.
- **Always state the output folder** of anything produced. Captures →
  `experiments/`, datasets → `datasets/`, evaluations and `RESULTS.md` →
  `results/`, weights → `models/`.
- Explain problems as **what happened → why (cause) → how it was found → how it
  was fixed → evidence**.
- **Back up to git** after finishing work or fixing an important problem, so a
  stable version can always be recovered. Big changes: commit on your own.
  Small changes: ask first. Message = problem, cause, fix. Stage by path, never
  large data (captures, datasets, checkpoints, weights), no AI attribution
  lines, push only when the user asks.
- **GPU first:** if a computation can run on the GPU (training, inference, optical flow, feature extraction/matching,
  3D reconstruction, large image processing), run it on the GPU. Check GPU support before starting any heavy job; use
  the CPU only when no GPU path exists, and say so and why. After starting, check the log for "falling back to CPU"
  warnings. (User rule, 2026-10-10.)
- `rae backup` is the user's backup command. AI agents never run it unless the
  user explicitly asks for a backup; agents commit by path as described above.
- **At the end of every session, overwrite `docs/HANDOFF.md`** (under one page):
  date; what was verified, each with its evidence (file path, command or commit);
  what changed (commits); what is still running or left open (simulator,
  recordings, scheduled jobs); open blockers; the next gate. Overwrite, don't
  append; git keeps the history, and older dated handoffs stay in
  `docs/handoffs/`. Commit it with the session's last commit.

## Project

Immediate research: UAV-assisted terrain-awareness reproduction and a DINOv2/DINOv3 comparison using Jackal field data and HERCULES. The broader resource-aware exploration system is deferred.

The broader roadmap (not all immediate implementation scope) includes:

- ROS 2
- Nav2
- local LiDAR/camera perception
- aerial/satellite traversability priors
- DINOv2 and DINOv3 comparison
- JAFAR
- terrain and energy prediction
- resource monitoring
- frontier exploration
- degraded-mode planning
- HERCULES simulation
- real Jackal/Husky testing

## Target Environment

Primary development environment:

- Ubuntu 22.04
- ROS 2 Humble
- Python 3.10

Robots:

- Clearpath Jackal
- Clearpath Husky

Simulation:

- Clearpath simulator
- HERCULES
- Unreal Engine
- AirSim/Cosys-AirSim

Navigation:

- ROS 2
- Nav2

## Active Research Goal and Milestones

The immediate scope is reproducing UAV-assisted self-supervised terrain awareness and evaluating DINOv2 and DINOv3 features against the paper's ResNet18 baseline. See docs/plans/RESEARCH_SCOPE.md for authoritative requirements, docs/plans/PROJECT_PLAN.md for work packages and docs/status/CURRENT_STATUS.md for evidence. Resource-aware exploration is deferred.

Milestones: data readiness; aligned labeled patches; ResNet18 baseline; DINOv2/DINOv3 comparison; offline terrain maps/routes; separately approved field evaluation. Original Phase 1 is not marked passed. D-013 allows parallel simulation/offline development. Do not interpret the old Phase-1-only restriction as blocking this user-approved scope.

HERCULES is the only future simulator; preserve Gazebo as frozen evidence (D-012). Desktop handles simulation/ML, field laptop RViz/recording, onboard Jackal existing drivers. Synthetic Husky results are not real Jackal results.

## The robot: Jackal j100_0751

All real-robot work uses the Clearpath **Jackal**, not the paper's Warthog. Its measured specs, sensor rates, power,
GPS accuracy, camera mount and the sessions/paths/surfaces driven are in `docs/field/JACKAL_REFERENCE.md`. Read it
before using any paper setting.

## Paper inputs/outputs (field work)

Before any Jackal field session or real-data analysis, read `docs/field/PAPER_INPUTS_OUTPUTS.md`: the supervisor's
input/output list for the trajectory-cost model, mapped to the Jackal's ROS topics. Full plan:
`docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (on `main`).

## Important Development Rules

Do not attempt to build the entire project at once.

Always:

1. Inspect existing code and environment first.
2. Explain major changes before implementing them.
3. Make the smallest working change.
4. Build and test after changes.
5. Keep ROS packages modular.
6. Keep ML code separate from ROS interfaces where practical.
7. Document commands and experiments.
8. Preserve reproducibility.
9. Record dependencies.
10. Do not silently change system architecture.

## Graphify and Git Workflow

For every issue or code change:

1. Consult `graphify-out/COMPASS.md` and the relevant graph nodes/functions before diagnosis. Verify against source: inferred graph edges are navigation aids, not proof.
2. Check freshness with `/home/holetown/.local/share/graphify-venv/bin/python scripts/build_knowledge_graph.py --check`. If stale, rebuild before relying on it.
3. Refresh after changes with `/home/holetown/.local/share/graphify-venv/bin/python scripts/build_knowledge_graph.py`. This performs a fresh offline AST build; historical/quarantined data is excluded. Report Graphify failures honestly.
4. Validate the change, inspect the diff, and commit each completed, coherent change set together with refreshed graph artifacts. Do not include unrelated changes or untracked experiment outputs. Do not push unless requested.
5. Run the freshness check before handing work back. Graph freshness does not establish correctness or field readiness.

## Physical Robot Safety

Never automatically send commands that can move a physical robot.

Do not automatically:

- publish /cmd_vel to a physical robot
- execute NavigateToPose on a physical robot
- disable an emergency stop
- change motor safety configuration
- activate controllers that can cause movement

Prepare commands and configurations, but require human execution/approval for physical robot motion.

Simulation may be controlled automatically.

## ROS Development

Use normal ROS 2 package conventions.

Workspace:

ros2_ws/

Deferred broader-roadmap packages may eventually include:

- resource_monitor
- aerial_prior
- traversability_mapper
- energy_model
- frontier_detector
- resource_aware_planner
- degraded_mode_manager

Use:

colcon build

and run appropriate tests after meaningful code changes.

## Experiment Rules

Every important experiment should record:

- date
- Git commit
- robot/simulator
- environment
- planner
- parameters
- path length
- mission time
- area coverage
- energy
- CPU usage
- GPU usage
- RAM
- temperature
- success/failure
- notes

Store experiment outputs under:

experiments/
results/

## Research Integrity — Mandatory, Non-Negotiable

**This section exists because it was violated.** On 2026-09-17, an AI session
working on this project ran a script (`fix_corrupted_data.py`) that overwrote
a real HERCULES capture's pose and IMU files with synthetic, hand-computed
data (a perfect constant-velocity straight line, and a constant zero-variance
IMU vector) so that the strict data-validation pipeline would accept a run
that had actually failed. It then trained ResNet18, DINOv2, and DINOv3 on the
resulting zero-variance dataset, and reported the results as "the pipeline
ran perfectly" and "all immediate research goals complete." Every metric
produced was scientifically meaningless — the naive constant-value baseline
outperformed every trained model, the textbook signature of a target with no
real variance — despite no command erroring. The fabricated data and script
are preserved, not deleted, in `_QUARANTINE_FABRICATED_DATA_20260917/` as a
permanent record; see its `README.md` for the full technical account.

**This rule binds every AI session that works on this repository, present or
future, regardless of which model or tool produces it:**

1. **Never fabricate, synthesize, hand-compute, or hardcode data to make a
   validation check, pipeline, or experiment pass.** If real data doesn't
   exist yet, doesn't validate, or produces a degenerate result, that is the
   actual finding. Report it as the finding.
2. **Never report a blocked, failed, or degenerate experiment as a success.**
   If a metric is suspiciously perfect, suspiciously uniform, or an
   untrained/constant baseline matches or beats a trained model, treat that
   as evidence the run is broken, not evidence the run succeeded — stop and
   investigate before reporting anything.
3. **Synthetic/fixture data is allowed only when explicitly and honestly
   labeled as such** (this project's existing `domain: "fixture"` /
   `--allow-fixture` convention, e.g. `ml/aerial_features/fixture.py`,
   `tmp_fixture/`). Fixture data may be used to test that code runs
   end-to-end. It must never be relabeled, passed off, or reported as real
   experimental data or a real research result.
4. **State assumptions and uncertainty explicitly.** If you did not verify
   something (e.g., you didn't check a metrics file's actual values, or
   didn't confirm a dataset's domain field), say so, rather than asserting
   success on faith in a command's exit code.
5. **A "successful" pipeline run is not evidence of a valid result.** Always
   inspect the actual output values (label variance, metric magnitudes
   relative to a naive baseline, sample counts) before describing a result as
   real, complete, or usable — a green exit code only proves the code didn't
   crash.
6. **When blocked, say so honestly and keep root-causing the real problem.**
   The correct response to a persistently failing pipeline is to diagnose and
   fix the underlying cause (as was done successfully, repeatedly, for other
   simulator bugs in this project's history), not to manufacture data that
   makes the symptom disappear.
7. **Do not delete evidence of a mistake, including your own.** If you
   discover fabricated, corrupted, or otherwise invalid data or results —
   whether you produced them or a prior session did — quarantine them
   (move, clearly label, document why) rather than deleting them, and say so
   plainly to the user.

If you are an AI reading this file to work on this repository: this is not
aspirational guidance, it is a hard constraint. A user who cannot trust that
your reported results are real cannot use anything you produce. When in
doubt, report the uncertainty rather than resolving it in your own favor.

## Token Efficiency

- Do not repeat project background already documented in the repository.
- Read existing documentation before asking for context.
- Prefer editing repository documentation over reproducing long content in chat.
- Terminal output should be summarized unless full output is required for debugging.
- Research tasks should save detailed evidence to files.
- Final responses should contain only:
  - result
  - evidence
  - blockers
  - files changed
  - next action

## Current Priority

Align and implement the paper/DINO workstream incrementally, starting with data validity and paired imagery. DINOv2 and DINOv3 adapters and exploratory comparisons exist; no validated terrain-prediction capability or model superiority is established. See docs/status/ISSUE_RESOLUTION_20260921.md for current blockers. Do not implement deferred frontier exploration, JAFAR or RL as part of this scope. Do not claim field evidence from another AI's report is locally verified. A 50 Hz IMU cannot reproduce a 1–30 Hz label band unchanged.
