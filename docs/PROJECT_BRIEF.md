# Project brief — UAV-assisted terrain awareness with DINO features

> **Historical brief (2026-09-28).** On 2026-10-13 the active project returned to resource-aware off-road exploration
> (D-017, `docs/plans/RESEARCH_SCOPE.md`). This brief describes the paper-reproduction workstream, which is now
> the aerial-prior component.
> Current project title and input/output contract (D-018, 2026-10-21): `README.md` and
> `docs/field/PAPER_INPUTS_OUTPUTS.md`.

*A self-contained summary for a reader who has not seen the repository (a person or another AI). State on
2026-09-28. Current state: `docs/HANDOFF.md`. Binding rules: `AGENTS.md`.*

## 1. The research question
**Can a drone photo of the ground predict how rough that ground will feel to a ground robot? And do modern
self-supervised image features (DINOv2, DINOv3) do this better than the ResNet18 used in the original paper?**

We are reproducing **Fortin et al., "UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation"**
(ICRA 2025, arXiv:2409.18253). The method works as follows:
1. A drone flies about 10–20 m above and a few metres ahead of a ground robot, photographing the ground straight down
   (nadir).
2. The robot then drives over that ground and its IMU records the vibration.
3. **Label:** `Mz = ln(1 + band power of vertical acceleration)`, computed with Welch's method (paper band: 1–30 Hz).
   A second label, Mω, uses angular rate. The paper's power label, Mp, is deferred.
4. **Input:** the image patch of the ground under the robot, cut from the drone photo using the drone's pose
   (a homography).
5. A model learns patch → Mz. No human labels are needed ("self-supervised"), because the robot's own IMU provides
   the labels.

Our extension compares the paper's ResNet18 (fine-tuned) with frozen **DINOv2 ViT-S/14** and **DINOv3 ViT-S/16**
features, each with a small regression head. The baselines are a constant predictor (training mean) and a 7-feature
colour ridge regression.

The long-term goal ("resource-aware exploration": energy-aware planning, frontier exploration, Nav2) is **deferred**
and is not part of the current work.

## 2. Setup
| Part | What |
|---|---|
| Simulator | **HERCULES** = Unreal Engine (now 5.4; 5.2 kept) + Cosys-AirSim. A simulated Clearpath Husky plus a quadrotor with a 1280×1280, 60° FOV nadir camera, controlled over RPC from Python. |
| Maps used | Cesium Google Photorealistic 3D Tiles (photogrammetry); Fab "Rural Australia" maps (`RuralAustralia_Example_01`); a spawned-rock test track on RA01 |
| Real robots | Clearpath **Jackal** (namespace `/j100_0751`, ROS 2 Humble), used by the user; a colleague's Husky. The drone is a DJI Mini 5 Pro. First outdoor Jackal session recorded on 2026-09-26 (section 6). |
| Machines | Desktop (Ubuntu 22.04, RTX PRO 6000): simulation and ML. Field laptop: RViz and recording. The Jackal's onboard computer runs only the stock drivers. |
| Evaluation | Leave-one-run-out cross-validation, plus a held-out track or area. Headline metric: RMSE minus the constant's RMSE (negative = better), with 95 % cluster-bootstrap intervals that resample whole runs. |

## 3. Pipeline (simulation)
```
launch simulator → survey from 60 m (photo + depth) → plan straight clear routes
→ capture: robot drives, drone glides ahead, logs images + IMU + poses on one clock
→ import: poses, homographies → labels (Mz) + image patches → dataset with acceptance gates
→ cross-validation of constant / colour ridge / ResNet18 / DINOv2 / DINOv3 → bootstrap intervals → RESULTS.md
```
The user runs everyday steps with one command, `rae` (`rae status`, `rae sim start`, `rae capture`, `rae check`,
`rae index`, …). The guide is `docs/USER_GUIDE.md`.

## 4. Repository structure
| Folder | Contents |
|---|---|
| `AGENTS.md` | Binding rules for every AI session: research integrity, robot safety, git habits |
| `docs/` | `HANDOFF.md` (current state), `CODEBASE_MAP.md` (pipeline and entry points), `USER_GUIDE.md`, `knowledge_base/` (every solved problem: symptom → cause → fix → evidence), `plans/`, `status/` (dated status reports), `audit/`, `outreach/`, `SIGNAL_AUDIT_2026-09-28.md` |
| `scripts/` | All runnable scripts (current and legacy, indexed in `scripts/README.md`): capture, survey, dataset building (`build_route_dataset.py`), evaluation (`loro_cv.py`, `bootstrap_eval.py`), positive control (`build_test_track.py`, `positive_control_pipeline.py`), and `field/` (Jackal recording and bag audits) |
| `ml/` | Plain-Python ML with no ROS: `terrain_costs/` (label maths), `aerial_features/` (capture import, homographies, patches), `traversability/` (ResNet18 + constant), `dinov2/`, `dinov3/`, `data_readiness/` (bag inventory). About 70 unit tests. |
| `tools/rae` | The user command |
| `simulation/` | HERCULES settings, level scripts, patches, Jackal plugin |
| `ros2_ws/` | ROS 2 packages for field integration (`resource_aware_bringup`, `terrain_geometry`) |
| `config/field/` | Jackal recording configuration |
| `experiments/` | Captures and session logs (raw streams stay local; record files are in git; `INDEX.md`) |
| `datasets/`, `models/` | Datasets and weights (not in git) |
| `results/` | Evaluations, `RESULTS.md` write-ups, figures (`INDEX.md`) |
| `rosbags/` | Field recordings (Git LFS) |
| `literature/` | The paper and related-work notes |
| `graphify-out/` | Auto-generated code graph used to navigate the code |
| `_QUARANTINE_FABRICATED_DATA_20260917/` | A permanent record of data an earlier AI session fabricated. It must never be used or deleted. |

## 5. History and results (all simulation)
| Date | Test | Outcome |
|---|---|---|
| 09-17 | An AI session fabricated IMU/pose data to pass validation | Quarantined; the research-integrity rules were written in response |
| 09-21 → 09-24 | Cesium photogrammetry, 5 surface types, up to 120 samples | **Null:** no model beats the constant. The diagnosis: even the true surface type does not predict vibration, because the robot feels mesh bumps the image cannot show. |
| 09-24 | Rural Australia road | Null. The "gravel road" turned out to be a far-distance rendering effect, and the claim was withdrawn. |
| 09-26 | **Positive control:** spawned rocks (fine gravel / smooth / coarse rock strips) that are both felt and visible from 20 m | **Pass.** Within the track (237 samples, 14 runs, constant RMSE 0.580): ResNet18 −0.355, DINOv2 −0.339, DINOv3 −0.314, colour −0.123. Transfer to a re-arranged held-out track: −0.161 / −0.187 / −0.199; colour-only and position-only fail. The models read the rocks, not colour or position. |

**Takeaway:** the pipeline is trustworthy and learns when a real visible signal exists. There is **no robust
backbone ranking** yet: the order flips between tests, and DINOv3 is under-trained by the fixed protocol (its
features are about 6× smaller in scale). All of this is simulation, so nothing is claimed about real terrain yet.

**Deviations from the paper:** label band 1–15 Hz in simulation, because the simulated IMU updates once per rendered
frame. The real Jackal IMU runs at 50 Hz (Nyquist 25 Hz), so real labels must use ≤ ~20 Hz instead of 1–30 Hz.

## 6. Where we are now (2026-09-28)
Real data has started. **Jackal outdoor session 1 (2026-09-26)** is the first real-robot recording
(`results/20260926_jackal_outdoor_s1/README.md`):
- The robot was driven by joystick in 3 straight passes of 50–58 m on asphalt, at 0.54 m/s.
- IMU, odometry and motor feedback were all recorded at 50 Hz with no timestamp faults. The D435 camera, the VLP-16
  lidar and GNSS were also recorded.
- **The vibration signal is strong and repeatable.** Median vertical band power (1–20 Hz, 2 s windows) is 0.29–0.30
  while moving vs 0.0004 standing still (about 720–746×). The three passes agree, outbound and return.
- **Limits:**
  - one surface only, so surface separation is untested;
  - **no drone video**, so none of the image steps has run on real data yet;
  - GNSS is standalone and wanders several metres;
  - a 15.5 Hz spectral peak appears in every pass and may come from the drivetrain;
  - the camera's position on the robot (camera → base_link) is unknown;
  - `imu_0_link` has two TF parents.
- The IMU runs at 50 Hz, so the label band is 1–20 Hz instead of the paper's 1–30 Hz (a declared deviation).

The earlier read-only audit (`docs/SIGNAL_AUDIT_2026-09-28.md`, from a 2026-09-14 stationary bag) still holds for
two points: the battery current sign is inverted (this matters only for the deferred Mp label), and the recording
config still says 1–30 Hz. Its addendum records what the outdoor session verified.

**Next gate:**
1. Reproduce the session-1 analysis on the desktop from the cleaned dataset (a private GitHub release).
2. Then run **session 2**: 2–3 surfaces, drone video over cones or markers visible from the air, clock-sync events,
   and a second speed to test the 15.5 Hz peak.

**Other real-data routes:**
- the paper authors' dataset (a request email is drafted in `docs/outreach/`, not sent yet);
- a colleague's drone footage plus Husky IMU data.

**Before any backbone claim:** a fair training protocol (standardised features or a head tuned per backbone).

## 7. Rules a helper must respect
- **Never fabricate or hand-make data** to pass a check, and never report a failed or null result as a success.
  A null is a finding.
- **Never command a physical robot to move.** Prepare commands for a human to run. Simulation may be automated.
- Keep simulated and real results separate. A synthetic Husky result is not a Jackal result.
- Mark claims VERIFIED (with evidence), NOT FOUND or UNKNOWN; do not fill values from memory.
- Outputs go to fixed folders (`experiments/`, `datasets/`, `results/`, `models/`), and every solved problem is logged
  in `docs/knowledge_base/`.
