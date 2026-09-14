# Research Gap

## Evidence Status

No research gap is validated yet. The repository currently provides a project
plan and engineering hypotheses, but the literature search, screening, evidence
extraction, and synthesis described in `LITERATURE_REVIEW.md` have not been
completed. Every gap below is therefore a **candidate gap**, not a claim about
the published literature.

The project is in Phase 1: System Setup and Baselines. Later-phase questions are
recorded here to guide evidence collection and experiment design; they are not
authorization to begin those phases.

## Problem Framing

The proposed system will explore unstructured outdoor terrain with a Clearpath
Jackal or Husky. Long-range frontier selection is intended to weigh information
gain against distance, traversability, predicted energy, and compute cost.
Local perception and Nav2 retain responsibility for immediate obstacle avoidance
and safety, while aerial/global information supplies uncertain prior knowledge
for longer-range decisions.

The central research question is:

> Can a classical frontier planner that explicitly accounts for terrain,
> energy, and compute resources improve useful off-road exploration efficiency
> while preserving local navigation safety and return-energy constraints?

Supporting questions are:

1. When and how should uncertain aerial/global priors influence a frontier
   decision without displacing local safety observations?
2. Which of DINOv2, DINOv2+JAFAR, and DINOv3 produces the most useful satellite
   features for this task under both predictive and resource metrics?
3. Does terrain-dependent energy prediction improve mission decisions beyond
   distance-only cost?
4. Can compute-aware scheduling or degraded modes preserve mission utility when
   onboard resources become constrained?
5. Which findings transfer from Clearpath/Gazebo integration tests and
   HERCULES photorealistic experiments to real Jackal/Husky operation?

## Validated Gaps

None at present. A gap may move into this section only after the review records:

- the exact scope and terminology searched;
- relevant prior approaches and their strongest contrary evidence;
- what is absent or inadequately evaluated;
- why that absence matters for off-road exploration; and
- which project experiment can address it.

## Candidate Gaps and Validation Requirements

### CG1 — Joint Classical Frontier Utility

**Candidate statement:** Existing evidence may not adequately evaluate a single
classical frontier-selection framework that combines information gain, distance,
traversability, terrain-dependent energy, and compute cost for off-road UGVs.

**Evidence needed:** A structured comparison of frontier utilities,
resource-aware exploration methods, target environments, cost terms, constraints, and
mission-level metrics.

**What would weaken or reject it:** Prior work that already evaluates these
terms jointly under comparable off-road conditions and reports sufficient
baselines, ablations, and resource measurements.

### CG2 — Safe Fusion of Local Observations and Global Priors

**Candidate statement:** The literature may lack well-validated boundaries for
using uncertain aerial/global traversability priors in long-range exploration
while local perception and Nav2 retain immediate safety authority.

**Evidence needed:** Methods that fuse global and local maps, represent prior
uncertainty, handle disagreement or stale priors, and report safety-relevant
failure cases.

**What would weaken or reject it:** Generalizable off-road evaluations that
already demonstrate this division of responsibility across varied terrain and
prior-quality conditions.

### CG3 — Controlled Satellite-Feature Comparison

**Candidate statement:** It is unknown whether DINOv2, DINOv2+JAFAR, or DINOv3
offers the best accuracy/resource trade-off for this project's
satellite-to-traversability task; published comparisons may not control the downstream task,
spatial split, input resolution, and compute budget needed to decide.

**Evidence needed:** Primary method sources plus comparable remote-sensing or
terrain studies, followed by a controlled project benchmark with identical data
splits, labels, predictor capacity, and predictive/resource metrics.

**What would weaken or reject it:** Existing controlled results on a sufficiently
matching task, dataset, and operating budget. Even then, local replication may
remain necessary because geography and labels can differ.

This candidate gap does not presume that newer or denser features are better.

### CG4 — Terrain-Dependent Energy in Exploration Decisions

**Candidate statement:** Distance cost alone may not represent energy use on
off-road routes, and terrain-dependent energy predictions may be insufficiently
integrated with frontier choice and return-energy reserves.

**Evidence needed:** UGV energy models with synchronized terrain, slope, motion,
voltage/current, and path data; evaluations of path-level prediction and planner
outcomes; and transfer results between environments or robot platforms.

**What would weaken or reject it:** Evidence that a simpler distance-based model
performs equivalently for the intended terrain and mission envelope, or prior
systems that already validate the proposed integration.

### CG5 — Compute-Aware Degraded Exploration

**Candidate statement:** Exploration systems may report algorithmic performance
without treating computation, inference latency, memory, or thermal/resource
state as explicit decision costs and degraded-mode triggers.

**Evidence needed:** Studies connecting measured compute state to planning or
perception schedules and mission-level outcomes, including the safety behavior
of degraded modes.

**What would weaken or reject it:** Mature methods with comparable onboard
constraints, explicit compute models, and end-to-end off-road evaluation.

### CG6 — Staged Simulation-to-Real Validation

**Candidate statement:** Results from ROS/Nav2 baseline simulation and
photorealistic/aerial simulation may not transfer uniformly to physical
Jackal/Husky missions, especially for traversability, energy, and resource
measurements.

**Evidence needed:** Prior simulation-to-real designs and paired project trials
that expose differences in sensing, dynamics, terrain interaction, energy,
compute timing, and failure modes.

**What would weaken or reject it:** Evidence that the relevant simulator outputs
are already calibrated and predictive for the target robots and environments.

## Testable Hypotheses

These hypotheses guide future experiments. They are not established findings.

| ID | Hypothesis | Required comparison | Indicative outcomes |
|---|---|---|---|
| H1 | Joint resource-aware frontier scoring improves exploration efficiency over classical frontier scoring without unacceptable safety or completion loss. | Resource-aware planner versus frontier baseline under matched maps, budgets, seeds, and time limits | Coverage, mission time, area/J, path length, success, interventions |
| H2 | An uncertainty-aware aerial/global prior improves long-range frontier choice over a local-only planner when the prior is informative, while graceful fallback limits harm when it is poor. | Local-only versus prior-aware planner across controlled prior quality and misalignment | Coverage, travel/energy cost, unsafe/rejected goals, regret, failure rate |
| H3 | DINOv2, DINOv2+JAFAR, and DINOv3 exhibit materially different predictive/resource trade-offs; the preferred method depends on measured task utility rather than model identity. | Same imagery, spatial splits, labels, downstream predictor, and budget | Prediction metrics, calibration, latency, memory, cache size, mission effect |
| H4 | Terrain-dependent energy cost yields better route-energy estimates and mission decisions than distance-only cost. | Distance-only versus learned/estimated terrain-energy model | Path energy error, total energy, area/J, return reserve violations |
| H5 | Compute-aware scheduling and defined degraded modes retain more useful exploration under constrained resources than a fixed full-rate pipeline. | Fixed-rate versus staged resource policies under reproducible constraints | Coverage, latency/deadlines, CPU/RAM, temperatures where safely available, success |
| H6 | Simulation rankings predict some but not all real-robot planner rankings, with transfer varying by metric. | Matched simulated and physical scenarios after simulation validation | Rank agreement, metric error, failure-mode overlap, calibration need |

Safety metrics and stopping conditions must be defined before testing. Physical
robot motion always requires human execution or approval under the project
safety rules.

## Planned Contribution, Subject to Validation

If the candidate gaps survive review and the hypotheses are supported, the
project contribution could be a modular classical exploration framework that:

- separates immediate local safety from uncertain long-range global guidance;
- evaluates aerial feature alternatives rather than assuming a preferred model;
- integrates terrain, energy, and compute state into frontier selection;
- provides explicit degraded and return-energy behavior; and
- reports a staged Clearpath/Gazebo, HERCULES, and real-robot evaluation with
  reproducible ablations.

This is a proposed contribution statement, not a novelty claim.

## Gap-Validation Workflow

1. Complete the documented literature searches and screening.
2. Populate the evidence table with verifiable methods, results, and
   limitations.
3. Build a claim-to-evidence matrix for each candidate gap, including evidence
   that contradicts it.
4. Narrow each gap by robot class, environment, task, metric, and resource
   constraint.
5. Move only supported gaps into the validated section and revise or remove the
   others.
6. Predefine baselines, ablations, splits, metrics, and stopping criteria before
   the corresponding experiment.
7. Record whether each result comes from Clearpath/Gazebo, HERCULES, or a real
   robot; do not merge those evidence levels without qualification.

## Phase Alignment

| Phase | Gap-related output |
|---|---|
| Phase 1 | Reproducible Clearpath/Nav2 and resource-monitoring baselines; no gap claim depends on later models yet |
| Phase 2 | Local traversability definitions, labels, uncertainty, and baseline |
| Phases 3–4 | Controlled aerial-feature and global-prior evaluation |
| Phase 5 | Terrain-dependent energy model and distance-only comparison |
| Phase 6 | Classical joint frontier utility and degraded-mode ablations |
| Phase 7 | Large-scale HERCULES evaluation and stress cases |
| Phase 8 | Simulation-to-real and Jackal/Husky validation |

## Open Decisions Requiring Evidence or User Input

- Final literature databases, coverage dates, and reviewer procedure.
- Operational definition and ground truth for traversability.
- Aerial imagery sources, licensing, spatial resolution, and geographic split.
- Predictive and resource metrics used to select among feature pipelines.
- Energy instrumentation, calibration method, and reserve policy.
- Compute-budget scenarios and safe degraded-mode thresholds.
- Specific HERCULES environments and matched real-world test sites.
- Minimum evidence required to call a candidate gap validated.
