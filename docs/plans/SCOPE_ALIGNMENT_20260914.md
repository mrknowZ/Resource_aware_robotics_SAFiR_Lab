# Scope alignment record — 2026-09-14

User request: checkpoint all current work on GitHub, then align files/folders and documentation to the UAV-assisted paper implementation with DINO.

Checkpoint pushed first: `835a57b`. Alignment changes only documentation and repository organization guides, plus the dataset README ignore exception. Existing ROS/ML implementation, launch paths, recordings and experiment results are preserved.

Updated entry points: README, AGENTS, RESEARCH_SCOPE, CURRENT_STATUS, PROJECT_PLAN, PHASES, ARCHITECTURE, RESEARCH_GAP, LITERATURE_REVIEW, EXPERIMENT_PROTOCOL and both paper/pilot plans. Added repository/folder guides and an active diagram; historical evidence documents have scope notices. Full old core plans are under archive/pre_dino_alignment_20260914/.

Validation:
- `git diff --check`: passed before staging.
- Core Markdown local links: checked and resolved.
- `python3 -m pytest ml/terrain_costs/test_labels.py -q`: 23 passed; one pre-existing SciPy/NumPy compatibility warning. No dependency changes made.
- No ROS source/build changes; colcon/runtime tests were not needed for this documentation-only alignment.
- No simulator, field recording, training, physical motion or robot-service operation performed.

Unresolved research dependencies: imported field evidence, paired aerial imagery/calibration, valid IMU sampling for labels, stable HERCULES vehicle physics, dataset/model implementation. DINOv2 checkpoint and detailed training settings remain to be pinned. Scope alignment grants no original phase PASS.
