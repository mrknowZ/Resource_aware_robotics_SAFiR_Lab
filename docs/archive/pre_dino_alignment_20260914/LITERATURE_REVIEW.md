# Literature Review

## Status and Scope

This document is a structured review scaffold for the resource-aware off-road
exploration project. No external literature search or citation verification has
been completed for this version. Consequently, it contains no claims about the
state of the art and no paper is treated as supporting evidence yet.

The review will support a classical resource-aware frontier planner whose
candidate-frontier utility considers information gain, travel distance,
traversability, energy, and computation. It will also establish the evidence
needed for later local/global terrain modeling, feature evaluation, simulation,
and real-robot validation. The project remains in Phase 1; this document does
not authorize implementation of later phases.

## Review Questions

1. How have autonomous exploration systems generated, filtered, and ranked
   frontiers in unknown outdoor environments?
2. Which local sensing signals and representations have been used to estimate
   off-road traversability, risk, and uncertainty?
3. How have aerial, satellite, elevation, or other global priors been fused with
   onboard observations without overriding immediate local safety?
4. How have learned visual features been evaluated for dense geospatial or
   terrain-prediction tasks, and what evidence would support a fair comparison
   of DINOv2, DINOv2 with JAFAR, and DINOv3 features?
5. Which variables, targets, and validation methods are used for
   terrain-dependent UGV energy prediction?
6. How have exploration planners incorporated energy budgets, compute cost,
   inference latency, thermal state, or degraded modes?
7. Which simulation-to-real evaluation designs are suitable for separating ROS
   and navigation integration results from photorealistic perception results?

## Topic Map

| Theme | Questions to extract | Project connection | Citation status |
|---|---|---|---|
| Classical frontier exploration | Frontier definition, information gain, candidate filtering, utility terms, replanning | Phase 1 baseline and Phase 6 planner | TBD |
| Outdoor and off-road exploration | Environment assumptions, unstructured-terrain challenges, failure modes | Jackal/Husky target domain | TBD |
| Local traversability | Sensors, geometric/visual cues, labels, map form, uncertainty, update rate | Phase 2 and Nav2 local safety | TBD |
| Aerial/global priors | Image source, georeferencing, resolution, fusion method, prior uncertainty | Phases 3 and 4 | TBD |
| Visual feature representations | Backbone, layer/scale, dense feature construction, adaptation, compute requirements | DINOv2 versus DINOv2+JAFAR versus DINOv3 evaluation | TBD |
| Energy prediction | Voltage/current measurement, terrain variables, target units, path aggregation, transfer between robots | Phase 5 | TBD |
| Compute-aware planning | Resource signals, compute-cost model, scheduling, degraded behavior | Resource monitor and Phase 6 | TBD |
| Safety and return constraints | Local vetoes, risk limits, reserve-energy logic, recovery behavior | Nav2 responsibility and degraded mode | TBD |
| Simulation and transfer | Simulator purpose, sensor fidelity, domain gap, calibration, real-world protocol | Clearpath/Gazebo, HERCULES, and Phase 8 | TBD |
| Evaluation and reproducibility | Baselines, ablations, metrics, datasets, seeds, released artifacts | Experiment protocol and reporting | TBD |

## Planned Search Method

### Sources

Searches are planned for IEEE Xplore, ACM Digital Library, Scopus or Web of
Science where available, and Google Scholar. arXiv may be used for discovery,
but publication status and later versions must be recorded. Official project,
dataset, and software documentation may be collected separately as technical
sources rather than counted as peer-reviewed evidence.

Access date, database, exact query, filters, result count, and exported record
file will be logged for every search. The final database list and coverage dates
are TBD.

### Search-String Families

The following are templates to refine and execute; they are not completed
searches:

- `(robot* OR UGV) AND (frontier exploration OR autonomous exploration) AND
  (outdoor OR off-road OR unstructured terrain)`
- `(robot* OR UGV) AND traversability AND (LiDAR OR camera OR multimodal) AND
  (terrain OR off-road)`
- `(aerial OR satellite OR overhead OR UAV) AND (traversability OR terrain cost)
  AND robot*`
- `(visual foundation model OR self-supervised visual feature) AND
  (remote sensing OR satellite OR aerial) AND (dense prediction OR terrain)`
- `(DINOv2 OR DINOv3 OR JAFAR) AND (satellite OR aerial OR remote sensing OR
  traversability)`
- `(UGV OR mobile robot) AND (energy prediction OR power model OR energy-aware
  planning) AND terrain`
- `(robot exploration) AND (compute-aware OR resource-aware OR degraded mode OR
  inference latency OR thermal)`
- `(off-road robot OR UGV) AND (simulation-to-real OR sim-to-real) AND
  (navigation OR traversability)`

Terms, spellings, date ranges, and field restrictions will be adapted per
database and recorded verbatim in a search log.

### Inclusion Criteria

A source should be included when it:

- addresses mobile-robot exploration, off-road navigation, traversability,
  terrain-dependent energy, onboard compute constraints, global terrain priors,
  or relevant simulation-to-real evaluation;
- describes a method, experiment, benchmark, dataset, or review with enough
  detail to extract evidence relevant to at least one review question;
- is available in sufficient form to verify its methods and findings; and
- has a clearly recorded publication/version status.

Sources focused on adjacent domains may be retained when the transfer to this
project is explicit and limitations are recorded.

### Exclusion Criteria

A source should be excluded when it:

- has no material connection to a review question;
- provides only promotional or unsupported claims;
- duplicates a later or more complete version of the same work without adding
  relevant information;
- cannot be inspected beyond a title or otherwise lacks enough information for
  reliable extraction; or
- concerns only structured-road routing without a transferable exploration,
  terrain, resource, or evaluation component.

Exclusion reasons will be logged rather than inferred after synthesis.

### Screening Process

1. Deduplicate records while preserving links between preprints, proceedings,
   journal versions, datasets, and software.
2. Screen title and abstract against the inclusion criteria.
3. Screen full text and assign one or more review themes.
4. Record a specific exclusion reason for every full-text exclusion.
5. Perform backward and forward citation searching on the final seed set.
6. Re-run key searches before final synthesis and record the update date.

Reviewer count, conflict-resolution procedure, and any screening software are
TBD. If only one reviewer is available, that limitation must be stated.

## Data Extraction

For every included source, record:

- stable citation key, full citation, DOI/URL, and publication status;
- research question and claimed contribution;
- robot/platform, environment, sensors, and data source;
- method, input representation, output, and uncertainty treatment;
- exploration utility or planning constraints, where applicable;
- training and evaluation split, baselines, ablations, and metrics;
- energy-measurement method and units, where applicable;
- reported runtime, compute hardware, latency, and resource measurements;
- simulator and real-world validation design;
- quantitative findings with table/figure/page location;
- limitations stated by the authors and limitations identified during review;
- relevance to this project and whether transfer requires an untested
  assumption; and
- artifact availability and reproducibility notes.

### Evidence Table Template

One row should represent one distinct experiment or finding when a paper
contains materially different evaluations.

| Citation key | Theme | Platform/environment | Inputs | Method/output | Comparator | Metrics | Supported finding | Uncertainty/limitations | Evidence location | Project relevance |
|---|---|---|---|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD—quote no more than needed and otherwise paraphrase | TBD | TBD page/table/figure | TBD |

### Feature-Comparison Extraction

Evidence concerning DINOv2, DINOv2+JAFAR, and DINOv3 must be comparable before
it is used to select a feature pipeline. Record at minimum:

- exact model/version and checkpoint provenance;
- input ground sampling distance, tile size, channels, and preprocessing;
- feature layer, spatial resolution, dimensionality, and aggregation;
- frozen, fine-tuned, or otherwise adapted status;
- label quantity and supervision regime;
- identical versus method-specific downstream predictor;
- spatially separated train/validation/test design;
- accuracy, calibration, uncertainty, latency, memory, energy, and cache size
  where measured; and
- failure cases by terrain, season, geography, and image source.

No feature family is the default winner. A selection requires controlled
project evidence as well as literature context.

## Quality and Applicability Appraisal

Each included result will be rated with a short justification for:

- internal validity: controls, leakage prevention, baselines, and statistics;
- construct validity: whether labels and metrics represent traversability,
  exploration utility, energy, or compute cost as claimed;
- external validity: variation in terrain, weather, platform, geography, and
  sensor conditions;
- reproducibility: availability of code, data, parameters, and evaluation
  details; and
- project applicability: compatibility with off-road UGVs, ROS/Nav2 boundaries,
  and onboard resource limits.

Ratings will use a defined rubric (TBD) and will not be collapsed into a single
score unless that scoring rule is justified in advance.

## Synthesis Plan

Evidence will first be synthesized narratively by theme. Quantitative pooling
will be considered only if tasks, inputs, metrics, and experimental designs are
sufficiently comparable. Conflicting results, negative findings, and missing
resource measurements will be retained. The synthesis will distinguish:

- peer-reviewed evidence from preprints and technical documentation;
- reported findings from this project's hypotheses;
- indoor/structured-environment evidence from off-road evidence;
- simulation-only results from real-world results; and
- algorithmic accuracy from end-to-end mission outcomes.

## Citation Placeholders

The following identifiers are deliberate placeholders, not citations or
evidence. They must be replaced only after a source has been retrieved,
screened, and entered in the evidence table:

- `[TBD-FRONTIER]` — classical frontier exploration and utility design
- `[TBD-LOCAL-TRAVERSABILITY]` — local off-road traversability estimation
- `[TBD-AERIAL-PRIOR]` — aerial/global terrain priors and local/global fusion
- `[TBD-DINOV2]`, `[TBD-JAFAR]`, `[TBD-DINOV3]` — exact primary method sources
- `[TBD-ENERGY]` — terrain-dependent UGV energy prediction
- `[TBD-COMPUTE]` — compute-aware planning and degraded modes
- `[TBD-SIM-REAL]` — simulation-to-real off-road validation

## References

TBD after the documented search and screening process. No bibliographic entry
has been validated in this repository yet.
