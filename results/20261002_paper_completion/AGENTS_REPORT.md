# Agents used to complete the paper — 2026-10-02

**How many:** 6 agents ran for this task, plus the main session that planned the work, reviewed the agents' output and
committed it. Agents never committed: every change was checked and committed by the main session after tests and a
live drone + Husky check. **None is running now** (paused at the user's request, 16:00–16:05 UTC).

Agent roles are defined in `.claude/agents/*.md`; the rules for parallel work are in `docs/agents/MULTI_AGENT_PLAYBOOK.md`.
The step-by-step record of every agent is in `WORKLOG.md` in this folder (one section per agent).

## Overview

| # | Name | Agent type | Job | Ran (UTC) | Status |
|---|---|---|---|---|---|
| 1 | W1 | `sim-operator` (the only one allowed to drive the simulator) | New recordings at 3 locations | 07:13–08:05 | **Done** |
| 2 | W2 | `data-builder` | Power label + paper-format datasets | 07:15–08:30 | **Done** |
| 3 | W3 | `evaluator` | Paper training method, Table I, Fig. 3, Fig. 4 | 07:05–≈08:40 | **Stopped by the usage limit**; its queued jobs finished at 14:43 |
| 4 | Reviewer | `code-reviewer` (read-only) | Check W2's code before committing | ≈ 08:35–08:45 | **Done** |
| 5 | W5 | `data-builder` | Fix how drone images line up with the ground | 15:45–16:04 | **Paused** (half done) |
| 6 | W6 | `evaluator` | Strict tests, power check, final models | 15:40–16:01 | **Paused** (tools ready, no training run yet) |

How the work was split: W1 recorded data → W2 turned it into datasets → W3/W6 trained and tested models; W5 fixed a data
problem that W3's results revealed; the reviewer checked code in between. W1 alone used the simulator; data and model
agents worked on separate files so they could run at the same time.

## 1. W1 — recordings (sim-operator) — done
- **Asked:** 24 straight drives with drone (20 m), Husky front camera and control log at Region A, Location C and
  Location D, 8 each, same protocol as earlier drives.
- **How:** wrote a run loop (`captures/run_captures.sh`), rebuilt each test track and checked it object-for-object
  against its record before driving, retried only drives where nothing was driven.
- **Result:** 24 driven, 19 valid (A 8/8, C 7/8, D 4/8). Two stalls in the rock are real outcomes, kept.
- **Problems found and solved:**
  - *GPU overload:* W3's training slowed the simulator, the IMU fell to 28/s and 3 D drives failed the sensor gate.
    W1 added a check that waits until the IMU rate is ≥ 55/s before each drive (`captures/imu_rate_probe.py`). The main
    session later re-drove the 3 runs (all PASS) and made the rule: no training while the simulator records.
  - *Track C rebuild not identical:* a fresh ground survey differed by under 1 mm in height; rebuilt with the original
    ground grid → identical; the non-identical one kept and labelled.
  - *"IMU logger did not start"* once: retried safely; cause not proven (likely the same GPU overload).

## 2. W2 — labels and datasets (data-builder) — done
- **Asked:** add the paper's power metric, build the datasets in the paper's format (1.5 m patches every 0.3 m), keep
  every view of each patch, and make sets for the camera-distance experiment.
- **How:** extended the label and dataset code (all new options off by default), checked the control log's clock
  against the pose log, built both views (drone and front camera) and paired them on identical patches.
- **Result:** datasets for Region A and Locations A/C/D, all passing acceptance (`datasets/README.md`).
- **Problems found and solved:**
  - *The paper's own label window was refused* (1.67 s, below the builder's 2 s minimum): the strict build kept almost
    nothing and was biased to slow driving. Built a declared deviation (window ≥ 2 s) instead of relaxing the rule; the
    main session accepted it.
  - *Power proxy first came out empty* (gap limit 0.25 s, but the recorder pauses 0.3 s at every photo): fixed to 0.5 s.
  - *Short IMU gaps blocked whole runs at Location C:* windows over a gap are still rejected, only the whole-run block
    was lifted (opt-in).
  - *Finding:* the simulated power signal follows the speed controller, not the rocks.
  - *Finding:* the front camera was level (0°) in the new recordings but tilted (−20°) at Region A — never pooled.

## 3. W3 — paper training method and first results (evaluator) — stopped early
- **Asked:** write the paper's exact training method and run Table I, the distance test (Fig. 3) and the blur test (Fig. 4).
- **How:** `scripts/paper_protocol_cv.py` (ResNet18 + 3-layer head, sigmoid, batch 256, lr 5e-5, 5-fold), a short
  pilot to fix the number of epochs (100) before any test result, then a detached job queue.
- **Result (Region A):** Table I inverted (front camera better); Fig. 3 reproduced for DINOv2/v3; Fig. 4 inverted.
- **Problems:** its GPU use caused W1's failed drives → it added a GPU guard: training pauses while the simulator
  records or while the file `GPU_HOLD` exists. The agent itself was cut off by the account's usage limit; its queued
  jobs still finished.

## 4. Reviewer — code check (code-reviewer, read-only) — done
- **Asked:** review W2's changes before they were committed.
- **Result:** nothing blocking. Two medium issues: smoothing pulled values next to a missing one towards zero (fixed by
  the main session for all three metrics, with a test); the power proxy scales with speed under the 2 s window (stated
  as a limit; the proxy is only judged against a prior-throttle baseline). Five low issues listed in the WORKLOG.

## 5. W5 — drone image alignment (data-builder) — paused
- **Asked:** test whether drone tilt explains the inverted results, without using the fiducial to build the fix.
- **How:** checked the settings (no gimbal), built a tilt-aware projection from the drone's logged attitude, and used
  the Husky's bumper only as an independent check.
- **Result so far:** the drone camera is fixed to the airframe; the fix halves the large alignment errors at every site
  (Region A p95 2.27 → 1.31 m). Region A corrected datasets and Location D (7 runs) are built.
- **Left:** corrected datasets for Locations A, C, D and the merged sets (`registration/build_w5.sh`).

## 6. W6 — strict tests and final models (evaluator) — paused
- **Asked:** results per location, train-on-two-test-on-third, the power check, the same tests on corrected drone data,
  and final models for the maps.
- **Result so far:** no models trained (the GPU was held for recordings). Wrote its prediction before training, the
  prior-throttle baseline (`scripts/mpsim_prior_throttle_baseline.py`), a paired comparison tool, a final-model trainer
  and a loader so the map builder can use the new models (tested on fixture data).
- **Left:** all its training runs (exact commands in its PAUSED entry in `WORKLOG.md`).

## Lessons for the next round
- Never train on the GPU while the simulator records (it lowers the sensor rate below the gate).
- One agent drives the simulator; data and model agents edit separate files; the main session commits.
- Ask agents to write a prediction before they see a result, and to stop at a clean point when paused.
