# Development milestones and original phase gates

The active paper/DINO workstream is defined in [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) and [PROJECT_PLAN.md](PROJECT_PLAN.md). It replaces the old assumption that no aerial/ML development can begin before all baseline gates pass. D-013 allows parallel simulation/offline work; D-014 identifies the immediate deliverable.

| Milestone | Current status | Completion evidence |
| --- | --- | --- |
| M1: sensor and capture readiness | In progress | Validated stationary bag, imagery/calibration plan, stable synthetic capture |
| M2: synchronized labeled patches | Software tested on fixtures; research data blocked | Traceable patches/labels, verified timing/projection and valid grouped splits |
| M3: ResNet18 baseline | Software and fixture smoke tested; research evaluation blocked | Reproducible training and held-out results against a constant predictor |
| M4: DINOv2/DINOv3 comparison | Not implemented | Same dataset/splits, pinned model, accuracy and resource comparison |
| M5: cost maps and offline planning | Not complete | Masked maps and repeatable uniform-cost vs terrain-cost route evaluation |
| M6: approved field evaluation | Not complete | Relevant prior validation, human-approved execution, measured results and limitations |

These milestones are not renumbered original phases and do not grant PASS to them. Original Phase 1 remains unpassed: historical Gazebo P1-A passed; P1-B's action succeeded but its safety gate failed. No new Gazebo rerun is planned (D-012). A HERCULES replacement acceptance protocol must be documented before it can close an old simulation gate.

Retain the original validation sequence for formal phase acceptance: simulation/offline validation, real stationary validation, human-approved controlled motion, phase experiment, simulation-to-real comparison, explicit PASS/freeze. Formal original phase completion remains ordered under D-013. Requiring a physical test for formal acceptance does not prevent offline model work now.

The [archived original phase definitions](PHASES.md) preserve historical gates and the deferred exploration roadmap. They are not instructions to resume Gazebo or implement every deferred component.
