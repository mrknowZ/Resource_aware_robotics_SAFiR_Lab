# UAV-Assisted Terrain Awareness — Project Briefing (as of 2026-10-04; updated 2026-10-06)

> **Historical brief (2026-10-06).** On 2026-10-13 the active project returned to resource-aware off-road exploration
> (D-017, `docs/plans/RESEARCH_SCOPE.md`). This brief describes the paper-reproduction workstream, which is now
> the aerial-prior component.
> Current project title and input/output contract (D-018, 2026-10-21): `README.md` and
> `docs/field/PAPER_INPUTS_OUTPUTS.md`.

**2026-10-06 audit update:** The current evidence and unresolved gates are consolidated in
[`results/20261006_sprint/FINAL_REPORT.md`](../results/20261006_sprint/FINAL_REPORT.md). Both new simulated substep
wheel-energy signals failed the unchanged validation criteria, so simulated Mp remains unavailable. E5's held-out
test locations are disjoint, but its validation patches share runs with training patches. The 53-drive trajectory
table is an outcome-label artifact, not a validated pre-drive trajectory predictor.

**For:** another AI or researcher who needs the whole picture fast: the idea, what was done, what was found, and where
the research is going. Everything here is backed by a file in this repository (paths given). **All results are from
simulation**; none is a real-robot result. (Exception, marked: §6 lists the first real Jackal label result, which
lives on branch `field/jackal-s1-s2-labels-20261004`.) Update log: `results/20261006_docs_update/CHANGELOG.md`.

**One-paragraph summary.** We reproduced Fortin et al., *UAV-Assisted Self-Supervised Terrain Awareness for Off-Road
Navigation* (ICRA 2025, arXiv 2409.18253, `literature/UAV-assited-paper.pdf`) in the HERCULES / Cosys-AirSim simulator
(Unreal Engine 5.4). A drone films the ground; a ground robot drives over it and its vibration becomes the label; a
model learns to predict, from a drone image of a 1.5 m patch, how rough that patch will feel; the predictions become a
cost map for path planning. **The paper's main claim reproduces:** on an unseen field, paths planned on the learned maps
had > 90 % less measured vibration than the straight path for 3–7 % more distance. **One claim did not reproduce at
first:** the paper finds drone images better than the robot's own front camera; in simulation the front camera won.
We traced this to the simulated drone camera having **no gimbal** (it tilts with the drone, so patches are misplaced);
correcting for tilt moves the result toward the paper. **The direct test (E5, stabilised camera) reproduced the
paper's direction:** the drone beats the front camera by +19 to +27 % for every model and metric under the strict
leave-one-location-out test. A caution found on 2026-10-06: the paper's own 5-fold split (protocol P) leaks labels
between neighbouring patches, so P numbers are inflated; the strict split and the map/drive tests are the evidence to
quote.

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
  Real Jackal data: two field sessions exist (asphalt 2026-09-26, grass 2026-10-04; §6); no drone video was recorded,
  so the paper's drone-vs-front comparison has not been run on real data.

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
| **Fig. 4** — blurring drone images hurts | Under P, blur **helps** (≈ −0.03 RMSE). *Corrected 2026-10-06:* this gain came from the protocol-P neighbour leak; with run-grouped or cross-track folds there is no reliable blur effect (−0.010 / +0.003 / +0.017) | **Neither contradicted nor confirmed** | `e3_blur/...`; `results/20261003_blur_investigation/WORKLOG.md` Steps 9–10 |
| **Table I with a stabilised (gimballed) drone (E5)** | 1456 paired patches, 23 new drives. UAV better for every model, metric and protocol. S (leak-free): Mz +26.6 % [+18.1, +33.6] / +23.3 / +22.9 %, Mω +19.0 / +22.2 / +22.7 % (ResNet18 / DINOv2 / DINOv3). P (leak caveat): +23.8 to +25.1 % | **Reproduced** (pre-registered G1–G3 hold) | `results/20261003_gimbal_experiment/e1_S/table1/TABLE1.md`, `e1_P/table1/TABLE1.md`, `WORKLOG.md` |
| **Mp** (power) | Not measurable (no battery model). *2026-10-06:* plugin wheel-energy counters failed pre-registered validation (T0, T3 pass; T1, T2, T4a, T4b, T6, T7 fail; `results/20261003_power_model/validation_results/RESULTS.md`); a per-substep re-validation is in progress. Mp_sim follows the speed controller: a throttle-only regression (RMSE 0.115) beats every image model (0.44–0.45 under S, worse than constant) | **Not reproducible yet** | `results/20261002_paper_completion/mp_sim/` |
| Transfer to an unseen location (not in the paper) | Drone view beats the constant at every held-out location, all models; front view fails at Location C | Works for the drone view | `e1_strict/ACD_r7_lolo/table1/TABLE1.md` |

Pre-registered tilt predictions (written before the results): (1) drone error drops — **held**; (2) gap moves toward
the paper — **held** (strongly for Mz, weakly for Mω); (3) blur stops helping — **failed** (later traced to the
protocol-P leak, not to tilt). E5 predictions G1–G3 (camera stays level; registration p95 ≤ 1.4 m; front advantage
gone) — **all held** (`results/20261003_gimbal_experiment/WORKLOG.md`).

**Protocol-P leak (2026-10-06).** Under P, a test patch's same-run neighbours (0.3 m away, overlapping label windows)
are in training. A no-image baseline that averages them beats the drone ResNet18 (Region A Mz 0.292 vs 0.359). With
leak-free splits the drone ResNet18 only matches a surface-type oracle; within-surface Spearman ρ ≈ 0 (except at strip
boundaries). Every P number above carries this caveat (`results/20261003_blur_investigation/WORKLOG.md` Steps 9–10).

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
| "Blur helps" (Fig. 4 opposite) | Protocol P folds by patch: same-run neighbours with near-identical labels sit in training | Run-grouped and cross-track folds; P reported only next to the leak baseline | `results/20261003_blur_investigation/WORKLOG.md` Steps 9–10, knowledge base `evaluation.md` |
| Wheel-energy counters not physical | Counter adds τ·ω once per game tick, from the last substep; wheel spin counted as energy | Per-substep integration in the plugin; re-validation running | `results/20261003_power_model/validation_results/RESULTS.md` |

## 6. Status on 2026-10-06 (supersedes the 2026-10-04 "work in progress" list; git keeps the old text)

- **E5 — stabilised drone camera: DONE.** See §4. Not yet done: training the husky_track-ground variant; the cause of a
  constant −0.3 m along-track registration offset is unexplained. Location D without pgD_run03: S ResNet18 Mz +14.2 %
  [−5.9, +34.7] (no reliable difference). `results/20261003_gimbal_experiment/WORKLOG.md`.
- **Blur investigation: DONE.** Cause = protocol-P neighbour leak (§4). `results/20261003_blur_investigation/`.
- **Battery / power (paper Mp): first validation FAILED; re-validation IN PROGRESS.** The per-game-tick wheel-energy
  counters react to terrain (T3: rock > smooth, replicated) but miss most climbing work (T1: 0.185 of m·g·h), depend
  on frame rate (T7) and on throttle (T2, T4a, T4b). Decision rule: not usable as Mp
  (`results/20261003_power_model/validation_results/RESULTS.md`). A plugin that integrates every physics substep is
  deployed; the same tests on new signals `P_shaft_ss` / `P_trac_ss` were pre-registered (`VALIDATION_PLAN.md` §9,
  2026-10-06 12:30 UTC) and are running. **No result yet.**
- **Planner drives (all three models): DONE in simulation.** Planned paths on the ResNet18 and DINOv3 maps had −95.4 %
  and −95.7 % Mz × m against same-session straight drives, ~18–20 % longer (DINOv2: −95 % on 2026-09-30). One track,
  2–3 drives each, no CIs (`results/20261006_planner_models/RESULTS.md`). Map error on that held-out track (3-seed mean,
  no CI): DINOv2 0.195, DINOv3 0.219, ResNet18 0.253, constant 0.552; ResNet18 under-predicts rock (0.96 vs 1.29)
  (`results/20261005_week08_presentation/model_check/pred_vs_measured.json`, branch `field/jackal-s1-s2-labels-20261004`).
- **Real Jackal labels (REAL robot, branch `field/jackal-s1-s2-labels-20261004`).** One asphalt road vs one grass strip:
  grass Mz ≈ 2.2×, motor energy ≈ +60 % at matched pitch; uphill costs energy, hardly vibration. One site per surface,
  different days (confounded); no drone video; no gravel. Indicative only
  (`results/20261004_jackal_s1_s2_labels/README.md` on that branch).
- **Paper outline** (`docs/paper/OUTLINE_2026-10-03.md`): updated with E5, blur, power and planner.

## 7. Research direction

1. **Camera question — answered in simulation (E5):** the stabilised drone beats the front camera, so the gimbal is a
   key design requirement. Remaining: htrack variant, the −0.3 m offset, real-drone data.
2. **Add physical power** to the simulator and test whether energy cost is learnable from images (the paper's Mp).
   First signal failed validation; per-substep re-validation running (§6).
3. **Fig. 4 (blur): explained** as the protocol-P leak. Open: a clean leak-free blur test with more data (G3 was
   inconclusive). Bigger open point: the drone model ≈ surface oracle; within-surface ranking is not learned.
4. **Robustness:** shadows (train with shadows or flag dark patches), other altitudes and speeds, more locations.
5. **DINOv2/v3 vs ResNet18:** DINO transfers better across locations; no robust overall winner yet.
6. **Real data:** Jackal field runs with drone footage (field checklist `docs/plans/REAL_DATA_READINESS_CHECKLIST.md`);
   measured battery current from the Jackal would give a real Mp. Physical robot motion always needs human approval.
7. **Paper:** a reproduction study, "what transfers and why the camera gimbal matters". Main weakness: simulation only
   (spawned props, 22–23 drives per experiment); the tilt explanation was formed after seeing the inverted result;
   E5 tested it on new data and it held. Report S and map/drive results first; P numbers only with the leak caveat.

## 8. Notes for an AI picking this up

- **Read first:** `AGENTS.md` (rules, research-integrity section), `docs/HANDOFF.md`, `docs/CODEBASE_MAP.md`,
  `docs/knowledge_base/` (every solved problem), `results/20261002_paper_completion/FINAL_REPORT.md`.
- **Hard rules:** never fabricate or hand-compute data to pass a check; report failures as findings; compare every
  model with a constant baseline; write predictions before results; one process drives the simulator at a time; no GPU
  training while it records; never auto-command a physical robot; commit by path, never data or weights.
- **Where things live:** captures `experiments/`, datasets `datasets/`, evaluations `results/`, weights `models/`
  (not in git). Each results folder has a `WORKLOG.md` with every step.
- **Pitfalls:** protocol-P (5-fold by patch) numbers leak same-run neighbour labels; the simulated Husky is 10× heavier than a real one and governed at ~0.85 m/s; the drone camera is
  body-fixed unless `--gimbal` is used; Region A front camera pitch differs from the other locations; Mp_sim is not
  power.
