# UAV-Assisted Terrain Awareness — Project Briefing (as of 2026-10-04)

**For:** another AI or researcher who needs the whole picture fast: the idea, what was done, what was found, and where
the research is going. Everything here is backed by a file in this repository (paths given). **All results are from
simulation**; none is a real-robot result.

**One-paragraph summary.** We reproduced Fortin et al., *UAV-Assisted Self-Supervised Terrain Awareness for Off-Road
Navigation* (ICRA 2025, arXiv 2409.18253, `literature/UAV-assited-paper.pdf`) in the HERCULES / Cosys-AirSim simulator
(Unreal Engine 5.4). A drone films the ground; a ground robot drives over it and its vibration becomes the label; a
model learns to predict, from a drone image of a 1.5 m patch, how rough that patch will feel; the predictions become a
cost map for path planning. **The paper's main claim reproduces:** on an unseen field, paths planned on the learned maps
had > 90 % less measured vibration than the straight path for 3–7 % more distance. **One claim did not reproduce at
first:** the paper finds drone images better than the robot's own front camera; in simulation the front camera won.
We traced this to the simulated drone camera having **no gimbal** (it tilts with the drone, so patches are misplaced);
correcting for tilt moves the result toward the paper. A direct test with a stabilised camera is running now.

---

## 1. The idea

- **Paper's question:** can a drone flying with a ground robot (UGV) learn, without human labels, which terrain is
  costly to drive on, and is the drone's top-down view better for this than the robot's own front camera?
- **Self-supervision:** the robot's own sensors label the terrain it drove over. Three metrics per patch:
  - **Mz** — vibration: ln(1 + band power of vertical acceleration);
  - **Mω** — bumpiness: norm of roll/pitch angular rates;
  - **Mp** — energy: ∫ battery current × voltage over the patch (paper platform: a Clearpath Warthog).
- **Model:** ResNet18 + 3-layer head with sigmoid output, labels min-max normalised, 1.5 m patches every 0.3 m,
  5-fold cross-validation. **Our addition:** frozen DINOv2 and DINOv3 features with the same head, for comparison.
- **Paper's experiments:** Table I (drone vs front camera), Fig. 3 (front-camera accuracy vs distance), Fig. 4 (blur
  on drone images = higher altitude), Fig. 5 (maps → planned paths on a field).
- **Why simulation:** repeatable terrain, exact robot and drone poses, cheap repeated drives, and no risk to hardware.
  Real Jackal field data is the next phase (not started for lack of time).

## 2. Setup

| Item | What we used |
|---|---|
| Simulator | HERCULES / Cosys-AirSim on Unreal Engine 5.4, map RuralAustralia_Example_01 (RA01) |
| Ground robot | Simulated Clearpath Husky (`CPHusky`, skid-steer). Runtime-verified: **500 kg** (real ≈ 50 kg), rear-wheel drive, 15 cm wheels, engine capped at 500 rpm = **speed governor ≈ 0.85 m/s**, steering by a yaw torque on the body |
| Drone | Multirotor flying 20 m above the ground ahead of the Husky; nadir camera 1280², 60° FOV, one photo per second |
| Front camera | Husky front camera at 2 Hz (pitch −20° at Region A, 0° at the newer locations — never pooled) |
| Terrain | Spawned props: strips of coarse rock, fine gravel and smooth (bare) ground, or round "blobs" for the field test |
| Locations | A (Region A, tilt 0.9°, bumps σ 0.15 m), C (~140 m SE, 3°, 0.35 m), D (~290 m S, 0.6°, 0.01 m), field E (unseen, west of D) |
| Drives | 0.9 m/s straight lanes (PI speed control); 8 per location per experiment |
| Compute | One RTX PRO 6000 (98 GB); never train while the simulator records (it drops the sensor rate) |

Start the simulator with `scripts/run_australia_simulation.sh all` (or `rae sim australia`); stop with
`rae sim stop` — never by closing the window (it hangs).

## 3. Method

- **Pipeline:** capture (`scripts/tt_capture_run.py` → `scripts/drive_straight_capture.py`) → dataset
  (`scripts/positive_control_pipeline.py`: labels, 1.5 m patches, 0.3 m spacing, multi-view) → pair drone/front views on
  identical patches → train/evaluate (`scripts/paper_protocol_cv.py`) → tables (`scripts/paper_table1.py`) → cost map
  (`scripts/build_costmap.py`) → path planning (`scripts/plan_drive_paths.py`) → drive test analysis
  (`scripts/analyze_drive_test.py`).
- **Declared deviation:** label window = max(1.5 m / v, 2 s) instead of the paper's 1.5 m / v (the paper's 1.67 s window
  kept no data with our IMU rules).
- **Mp substitute:** the simulator has no battery model, so we used **Mp_sim = ∫ throttle × speed** (commanded energy)
  and always compared it with a baseline predicting it from the previous 5 s of throttle.
- **Protocols:** **P** = the paper's 5-fold split by patch; **S** (strict, ours) = train on two locations, test on the
  third. 3 seeds; 95 % cluster bootstrap by drive.
- **Integrity:** predictions written and committed before results (pre-registration); every model compared with a
  constant baseline; degenerate results reported as findings. The project once suffered a fabricated-data incident
  (see `AGENTS.md`), so these rules are strict.

## 4. Results versus the paper

| Paper | Our result (simulation) | Verdict | Evidence |
|---|---|---|---|
| **Fig. 5** — maps from drone images give paths that avoid rough terrain | Unseen field E, 12 drives all PASS: Mz path had ≤ 0.3 % of the straight path's Mz × m, Mω path 7–8 % of its Mω × m; paths 3–7 % longer | **Reproduced** (Mz, Mω) | `results/20261002_paper_completion/e4_fig5/RESULTS.md`, `fig5_field_E.png` |
| **Table I** — drone beats front camera | Paper split P, pooled A/C/D: front better for ResNet18 (Mz −26 %, Mω −27 %); DINO: tie. Strict S: no reliable difference on Mz; DINOv2 Mω favours the drone (+9.7 %) | **Not reproduced** with the uncorrected drone camera | `results/20261002_paper_completion/e1_table1/ACD_r7_p15/table1/TABLE1.md`, `e1_strict/ACD_r7_lolo/table1/TABLE1.md` |
| (cause) | Drone camera is body-fixed; tilt-aware registration halves the misplacement (p95 2.27 → 1.31 m) and lowers drone error (strict Mz: all three models, CIs < 0) | Cause confirmed on re-processed data | `results/20261002_paper_completion/registration/validation_table.md` |
| Table I, tilt-corrected drone | ResNet18 front lead 26 % → 18 % (P); strict S: tie for Mz, **drone better for Mω with DINOv2 (+13.6 %) and DINOv3 (+11.8 %)** — the paper's direction | **Partly reproduced** | `e1_table1/ACD_r7_tiltreg_p15/table1/`, `e1_strict/ACD_r7_tiltreg_lolo/table1/` |
| **Fig. 3** — front camera good only close to the robot | DINO front camera never reliably better than the drone; reliably worse from 5–6 m. ResNet18 front stays better to ~9 m | Reproduced for DINO only | `e2_distance/regionA_p15/*/report/DISTANCE_REPORT.md` |
| **Fig. 4** — blurring drone images hurts | Blur **helps** (≈ −0.03 RMSE at 3–8 m), also after tilt correction | **Opposite**; under investigation | `e3_blur/regionA_p15[_tiltreg]/BLUR_REPORT.md` |
| **Mp** (power) | Not measurable (no battery model). Mp_sim follows the speed controller: a throttle-only regression (RMSE 0.115) beats every image model (0.44–0.45 under S, worse than constant) | **Not reproducible yet** | `results/20261002_paper_completion/mp_sim/` |
| Transfer to an unseen location (not in the paper) | Drone view beats the constant at every held-out location, all models; front view fails at Location C | Works for the drone view | `e1_strict/ACD_r7_lolo/table1/TABLE1.md` |

Pre-registered tilt predictions (written before the results): (1) drone error drops — **held**; (2) gap moves toward
the paper — **held** (strongly for Mz, weakly for Mω); (3) blur stops helping — **failed**.

## 5. Problems met and how they were solved

| Problem | Cause | Fix | Where recorded |
|---|---|---|---|
| Drone view lost to the front camera | No gimbal: patches misplaced when the drone tilts | Tilt-aware projection; now a software gimbal (E5) | `docs/knowledge_base/data_pipeline.md`, `simulator.md` |
| Recordings failed the sensor gate | GPU training slowed rendering; IMU fell to 28/s | No training during recording (`GPU_HOLD` file + guard); IMU-rate probe before each drive | `docs/knowledge_base/capture.md` |
| The paper's label window kept no data | 1.67 s < 2 IMU cycles rule | Declared deviation: ≥ 2 s window | `results/20261002_paper_completion/datasets/README.md` |
| Smoothing pulled values next to gaps toward zero | Zero-filled convolution | Normalised convolution + test | `ml/terrain_costs/labels.py` |
| "Throttle hardly matters" (top speed ~0.88 m/s) | 500 rpm engine cap = speed governor (runtime-verified) | Understood; affects any power model | `results/20261003_power_model/` |
| Test site unreachable | Invisible map wall (`BlockingVolume_1`) | Use only sites the drone reaches at working altitude | `docs/knowledge_base/simulator.md` |
| Simulator hung after the window was closed | UE 5.4 standalone does not exit | Always `rae sim stop` | `docs/knowledge_base/simulator.md` |
| Pausing the simulator for photos corrupted logs | `simPause` freezes physics but not time stamps | Never pause during a capture | `docs/knowledge_base/simulator.md` |
| Tree shadows read as rough ground | No cast shadows in training data; predictions fall to the training mean | Not fixed (needs shadowed training data); did not change the Fig. 5 paths | `e4_fig5/shadow_analysis/RESULTS.md` |
| Report overstated four results | Wording from headline rows | Corrected after an independent check of every row | `FINAL_REPORT.md` (corrected) |

## 6. Work in progress (2026-10-04)

- **E5 — stabilised drone camera** (`results/20261003_gimbal_experiment/`). A software gimbal keeps the camera nadir
  (render-time tilt median 0.009°, max 0.28°, while the drone tilts up to 8°). 23 valid drives recorded (D 8, C 8, A 7).
  Pre-registered predictions G1 (camera stays level), G2 (registration error ≤ 1.4 m p95 and no longer tracks tilt), G3
  (front-camera advantage < 18 % under P; none under S). Next: datasets → training → scoring.
- **Battery / current (paper Mp)** (`results/20261003_power_model/`). Unreal's Chaos physics computes per-wheel drive
  torque and wheel speed every step; nothing exposes them yet. Plan (approved): a small plugin change adding wheel
  energy counters (∫ Σ τ·ω dt) to the Husky state, with a backup and rollback; then an electrical model (gearbox, DC
  motor, driver, battery, constant electronics load; `ELECTRICAL_MODEL.md`); then pre-registered physics tests (uphill
  power ≈ m·g·v·sin θ, rock vs smooth at fixed throttle, controller independence). Limits: the simulated Husky has no
  rolling resistance and turning costs no wheel power; the label will be called "electrical energy modelled from
  simulated mechanical power", never "measured power".
- **Why blur helps** (`results/20261003_blur_investigation/`): hypotheses include aliasing (patches are point-sampled
  at 23 mm/px from 18.8 mm/px images, then upsampled 64 → 256 px), label smoothness, and regularisation.
- **Paper outline** (`docs/paper/OUTLINE_2026-10-03.md`): claims table linked to evidence.

## 7. Research direction

1. **Close the camera question** with the gimbal experiment (E5). If the stabilised drone matches or beats the front
   camera, the paper's Table I holds and the gimbal is a key design requirement.
2. **Add physical power** to the simulator and test whether energy cost is learnable from images (the paper's Mp).
3. **Explain or fix Fig. 4** (blur): resolution and anti-aliasing of patches; higher-resolution patches.
4. **Robustness:** shadows (train with shadows or flag dark patches), other altitudes and speeds, more locations.
5. **DINOv2/v3 vs ResNet18:** DINO transfers better across locations; no robust overall winner yet.
6. **Real data:** Jackal field runs with drone footage (field checklist `docs/plans/REAL_DATA_READINESS_CHECKLIST.md`);
   measured battery current from the Jackal would give a real Mp. Physical robot motion always needs human approval.
7. **Paper:** a reproduction study, "what transfers and why the camera gimbal matters". Main weakness: simulation only
   (spawned props, 22–23 drives per experiment); the tilt explanation was formed after seeing the inverted result, so
   E5 is its first test on new data.

## 8. Notes for an AI picking this up

- **Read first:** `AGENTS.md` (rules, research-integrity section), `docs/HANDOFF.md`, `docs/CODEBASE_MAP.md`,
  `docs/knowledge_base/` (every solved problem), `results/20261002_paper_completion/FINAL_REPORT.md`.
- **Hard rules:** never fabricate or hand-compute data to pass a check; report failures as findings; compare every
  model with a constant baseline; write predictions before results; one process drives the simulator at a time; no GPU
  training while it records; never auto-command a physical robot; commit by path, never data or weights.
- **Where things live:** captures `experiments/`, datasets `datasets/`, evaluations `results/`, weights `models/`
  (not in git). Each results folder has a `WORKLOG.md` with every step.
- **Pitfalls:** the simulated Husky is 10× heavier than a real one and governed at ~0.85 m/s; the drone camera is
  body-fixed unless `--gimbal` is used; Region A front camera pitch differs from the other locations; Mp_sim is not
  power.
