# Active research scope — 2026-09-14

The immediate objective is to reproduce the UAV-assisted self-supervised terrain-awareness pipeline and evaluate a DINO feature extension. The broader resource-aware exploration framework remains a deferred objective. User authorization in the project conversation supersedes the former Phase-1-only implementation restriction; this alignment does not authorize robot motion or claim completed experiments.

## Reference and extension

Reference: Fortin et al., [UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation](https://arxiv.org/html/2409.18253v2), version 2. Sections III–IV were checked on 2026-09-14. The paper trains a ResNet18 terrain predictor; DINO is our proposed extension, not the paper's original backbone.

Our pipeline: synchronized aerial imagery and ground-robot measurements → terrain-aligned patches → proprioceptive labels → ResNet18 baseline and DINO-feature regression → terrain-cost maps → offline route comparison → separately approved deployment evaluation.

Comparison models: DINOv2 and DINOv3, explicitly requested by the user. Neither feature adapter is implemented yet. Exact checkpoint, feature pooling, preprocessing, frozen-versus-fine-tuned policy and dependency versions must be recorded before training. First comparison uses frozen features and a small regression head; this is a project design choice, not a reproduced paper setting.

## Required scope

- Reliable stationary and then human-approved moving Jackal data; separately labeled HERCULES synthetic data.
- Paired aerial imagery, pose, timestamps, calibration, patch identity and IMU measurements before claiming an aerial training dataset.
- Mz and Momega labels with platform-aware windows and validated sampling. Mp is deferred unless measured battery voltage and current support it; an energy proxy must never be called measured Mp.
- Reproducible splits by site/run with all views of a patch in one split; fit normalization on training data only.
- Same labels and splits for a constant predictor, ResNet18, DINOv2, and DINOv3 regression. Ground-versus-aerial comparison only when paired imagery exists.
- Report prediction error and compute/storage cost; do not promise improved accuracy or novelty.
- Cost maps and offline shortest-path versus predicted-cost route evaluation before live navigation.

## Deferred scope

Frontier exploration, full energy/compute-aware mission utility, degraded modes, JAFAR and reinforcement learning are outside the immediate deliverable. Do not remove historical implementation or claim these are completed.

**Update 2026-10-01 (D-016):** trajectory-outcome prediction is now in scope — time, energy (from verified battery voltage and current only), discovered area, speed loss ΔV and risk, predicted from the aerial view and a reference trajectory ([plan](TRAJECTORY_OUTCOME_PLAN_2026-10-01.md)). Frontier exploration as a planner, degraded modes, JAFAR and reinforcement learning remain deferred.

## Machines and constraints

Desktop: HERCULES, preprocessing, training and offline evaluation. Field laptop: RViz and recording. Jackal onboard: existing drivers and sensor publishing; deploy extra components only when required and verified compatible.

HERCULES is the only future simulator (D-012); Gazebo remains frozen. D-013 permits parallel offline development; original phase PASS/freeze gates remain unpassed where evidence is missing. No motion, onboard-service change, GPU-stack modification or training run is authorized by this documentation update. Existing session authorization applies to later tasks.

## Immediate evidence gaps

Field handover reports a 50 Hz IMU. Its Nyquist frequency is 25 Hz, so it cannot reproduce the paper's 1–30 Hz vibration band unchanged. Verify actual timestamps and sensor output configuration; obtain suitable higher-rate measurements or preregister a lower-band adaptation and label it explicitly. Do not silently resample to claim recovered high-frequency content.

No real camera stream or paired UAV imagery has been verified here. A stationary sensor bag is a hardware baseline, not a training dataset. HERCULES Husky physics instability must be resolved and sensor realism assessed before using its labels as physical terrain evidence.

## Authority

Use this document for scope, ../status/CURRENT_STATUS.md for evidence, PROJECT_PLAN.md for deliverables, and PHASES.md for milestone gates. Historical documents in archive/ preserve earlier plans and are not current instructions.
