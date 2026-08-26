# Experiment Protocol

## Purpose and Scope

This protocol defines how experiments for resource-aware off-road exploration are planned, executed, validated, and reported. It applies to Clearpath/Gazebo, HERCULES, and eventual Jackal or Husky trials. During Phase 1, use it only for the reproducible ROS 2, Nav2, simulation, and resource-monitoring baseline.

The protocol does not authorize an experiment, physical-robot motion, GPU access, package installation, or storage changes. Those actions remain subject to the project safety rules and explicit approvals.

## Core Principles

- Register the hypothesis, primary metric, success criteria, and exclusions before a run.
- Change one experimental factor at a time when comparing planners.
- Keep safety-related local perception and Nav2 behavior constant across planner comparisons.
- Treat raw data as immutable. Derive results with versioned scripts and configurations.
- Append experiment records and amendments; do not rewrite completed records.
- Report failed, aborted, and invalid runs as well as successful runs.
- Never infer or fabricate a missing measurement. Mark it `not_collected` and explain why.

## Baseline Ladder

| ID | Baseline | Included capability | Excluded experimental capability |
|---|---|---|---|
| B0 | Standard Nav2 | Nav2 navigation over a fixed, predeclared route or goal set | Autonomous frontier selection and resource-aware scoring |
| B1 | Frontier exploration | Frontier detection and scoring from information gain and travel distance | Learned traversability, aerial priors, and resource cost |
| B2 | Local traversability-aware exploration | B1 plus onboard local terrain/traversability cost | Aerial/global priors and resource cost |
| B3 | Aerial-prior exploration | B2 plus registered aerial/global prior information | Explicit energy and compute-aware frontier cost |
| B4 | Resource-aware exploration | B3 plus energy cost, compute cost, degraded modes, reserve constraint, and return behavior | None of the planned resource-aware components |

B0 is a navigation reference rather than an autonomous exploration method. Its route or goal sequence must be declared before the run. B1 through B4 must use the same immediate-safety layer wherever technically possible. Features not yet implemented must be marked `not_available`; do not simulate their inclusion in a baseline label.

## Experiment Registration

Before each comparison, record:

- experiment ID and run status;
- research question, alternative hypothesis, and null hypothesis;
- independent variable and exact B0–B4 baseline;
- primary metric and expected direction of change;
- secondary metrics;
- evaluation area and coverage definition;
- planned repetitions and random seeds;
- start, completion, timeout, abort, and invalidation criteria;
- controlled variables;
- intended analysis and aggregation method;
- known risks and required approvals.

A hypothesis should be falsifiable. For example: “Under the same world, start state, and mission budget, B1 increases mapped-area coverage over B0.” Define the magnitude or statistical test before collecting data whenever the experiment supports it.

## Required Metadata

Record metadata in the experiment entry and, when practical, in a machine-readable manifest:

- UTC start and end time, with local timezone recorded separately;
- Git commit, branch, and whether the worktree was dirty;
- patch or change reference for any uncommitted experiment code;
- host identifier, operating system, ROS distribution, Python version, and workspace overlay order;
- robot model or simulator and version;
- world, map, terrain, route, initial pose, goal set, and coordinate frames;
- baseline ID, planner implementation, launch file, parameters, and configuration hashes;
- sensor set, topic names, message types, QoS, and expected rates;
- mission budget, speed/acceleration limits, reserve threshold, and return policy;
- random seeds and deterministic/nondeterministic settings;
- operator, observer, and approval references where applicable;
- data collection clocks, units, sampling rates, and metric sources;
- deviations, interventions, faults, and safety events.

Record dependency or image identifiers when they materially affect reproducibility. Do not install or update dependencies as part of experiment logging.

## Controlled Variables

Keep the following fixed within a comparison unless one is the declared independent variable:

- robot/simulator model, payload, sensor configuration, and local safety stack;
- world/map revision, evaluation boundary, start pose, and goal or frontier initialization;
- terrain and obstacle layout; for real trials, record weather, surface condition, and lighting;
- initial battery state of charge or simulated energy state;
- mission timeout, distance/coverage stop condition, and return-energy reserve;
- Nav2 controller, planner, costmaps, recovery behaviors, speed limits, and tolerances;
- map resolution, coverage threshold, coordinate registration, and traversability thresholds;
- compute hardware, CPU execution policy, background workload, and network conditions;
- software commit, package versions, configuration, random seed set, and logging rates.

If a variable cannot be controlled, measure it when authorized and report it as a covariate. Document every deviation before interpreting results.

## Metric Definitions

Use SI units and a shared experiment time interval. Store time series in addition to summaries when available.

| Metric | Required definition and reporting |
|---|---|
| Coverage | `evaluated explored area / eligible evaluation area * 100`, in percent. Declare eligible bounds, cell resolution, and the rule that classifies a cell as explored. Also report explored area in m². |
| Mission time | Seconds from the declared start event to completion, timeout, abort, or invalidation. State which event ended the run. |
| Path length | Integral of planar position increments in metres over the declared pose source. Record whether the source is odometry, localization, or ground truth and any filtering threshold. |
| Energy | Joules from the time integral of power. Prefer synchronized voltage and current (`power = voltage * current`); otherwise identify the calibrated source. Report total energy and, where useful, J/m and m²/J. |
| CPU | State whether the scope is host, process tree, container, or selected nodes. Report time-weighted mean, p95, and maximum utilization, plus CPU-seconds when available. |
| GPU | Collect only after explicit user approval for GPU interaction. If approval is absent, report `not_collected: GPU approval absent`, not zero. When approved, record scope/source and mean, p95, and maximum utilization. |
| RAM | Report scope/source and mean, p95, and maximum resident or used memory in MiB/GiB. |
| Temperature | Identify each sensor and location and report mean and maximum in degrees Celsius. GPU temperature is a GPU interaction and requires explicit approval; without it, omit that sensor and record why. |
| Success | Boolean result evaluated against predeclared criteria, accompanied by the terminal state and reason. |
| Interventions | Count and timestamp operator, safety, planner, recovery, reset, and data-collection interventions by category. |
| Return outcome | Record whether return was requested, trigger reason, reserve estimate at trigger, whether the defined home region was reached, time/energy to return, and reserve at completion. Use `not_applicable` when no return behavior was in scope. |

Optional derived metrics include coverage rate (m²/s), area per joule (m²/J), energy per metre (J/m), area per CPU-second, planner latency, replanning count, goal failures, and localization error. A derived result must name its input artifacts and analysis script revision.

## Trial Design and Repetitions

- Use the same declared seed set and initial conditions across B0–B4 when supported.
- Randomize or counterbalance run order when drift, battery state, weather, or warm-up effects may bias results.
- Use at least the preregistered number of repetitions; do not stop early solely because a desired trend appears.
- Aggregate repeated runs with sample count, central tendency, dispersion, and individual-run results.
- Define outlier and exclusion rules before analysis. Preserve excluded runs and state the reason.
- Separate tuning, validation, and final test environments to avoid reporting tuning performance as held-out performance.

## Artifact Layout

Use the same experiment ID across all top-level artifact directories:

```text
experiments/<experiment_id>/
  manifest.yaml
  experiment.md
  configuration/
  command_log.txt
  validation.md

rosbags/<experiment_id>/
  <recorded bag files and bag metadata>

results/<experiment_id>/
  metrics.csv
  summary.md
  events.csv
  plots/
  analysis_manifest.yaml
```

`experiments/` holds intent, metadata, configuration snapshots, approvals, and operational notes. `rosbags/` holds raw recorded messages. `results/` holds reproducible derived artifacts. Large datasets must not be moved, linked, or assigned to the unverified HDD until its device, mount, filesystem, and intended policy have been separately confirmed.

Do not overwrite raw bags or raw telemetry. If processing changes, create a new result revision and record the source artifact checksums. Avoid committing large binary artifacts to Git unless a later repository policy explicitly requires it.

## Naming Convention

Use:

```text
YYYYMMDDTHHMMSSZ_<platform>_<environment>_<baseline>_rNN
```

Example:

```text
20260826T143000Z_jackal_clearpath-gz_b1_r01
```

Use UTC, lowercase ASCII, hyphens within a field, underscores between fields, and a two-digit or larger repetition number. Never reuse an experiment ID. Derived files should begin with the same ID or live under its uniquely named directory.

## Pre-Run Validation

Before execution, confirm and record:

- the experiment entry, hypothesis, baseline, controls, and stop criteria are complete;
- the code/configuration identity and artifact destinations are unambiguous;
- the intended platform is simulation or physical hardware;
- required topics, frames, timestamps, and metric sources are defined;
- clocks and frame transforms are consistent enough for the planned analysis;
- expected disk usage fits approved existing storage without modifying devices or mounts;
- simulator state, start pose, world revision, and seed match the manifest;
- required human and hardware approvals are present;
- GPU-dependent collection or execution is disabled unless explicitly approved.

This section describes what an authorized operator should validate; it does not authorize robot motion or GPU inspection.

## Post-Run Validation

After a run:

1. Record the terminal state and whether success criteria were met.
2. Verify that required artifacts exist and are readable without changing the raw data.
3. Check recording duration, timestamps, required topic presence, sampling gaps, and obvious clock discontinuities.
4. Record file sizes and checksums for raw and configuration artifacts when practical.
5. Label missing, truncated, corrupt, or unsynchronized data explicitly.
6. Mark the run `valid`, `invalid`, or `valid_with_deviations`, with a reason.
7. Generate results only from named inputs using a versioned analysis script and configuration.
8. Append the completed entry to `EXPERIMENT_LOG.md`; add future corrections as amendments.

## Safety and Approval Boundaries

### Simulation

Simulation may be controlled automatically when it cannot command a physical robot. Confirm that ROS domains, bridges, and command topics cannot reach physical hardware before sending simulated motion commands. Record simulator faults, resets, and manual interventions.

### Physical Jackal or Husky

No automated agent may publish motion commands, execute `NavigateToPose`, activate motion-capable controllers, disable an emergency stop, or change motor safety settings on a physical robot. A physical trial requires explicit human approval and execution, a named safety operator, a tested emergency stop, a bounded operating area, communication-loss behavior, abort criteria, and a return/recovery plan. Record the approval and safety checklist in the experiment artifacts.

### GPU

Until the user gives explicit approval, do not inspect or probe the GPU, run GPU diagnostics, collect GPU telemetry, run GPU workloads, enable acceleration, change GPU-related environment or container settings, or install/remove/update/configure drivers, CUDA, cuDNN, nvcc, firmware, or power settings. This includes GPU usage and GPU-temperature monitoring. CPU-only experiments may continue if otherwise authorized. Any future approval must be recorded with its exact scope; permission for one action does not imply permission for others.

## Experiment Log Policy

Use `docs/EXPERIMENT_LOG.md` as an append-only human-readable index and record. Copy its template for each run. Do not fill in the template itself or silently edit an older entry. To correct a completed entry, append an amendment that cites the original experiment ID, explains the correction, and preserves the original result.
