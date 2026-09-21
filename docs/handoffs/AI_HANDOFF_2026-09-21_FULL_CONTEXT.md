# AI HANDOFF — 2026-09-21 — FULL CONTEXT

> **Superseded status/recommendations:** see [current issue resolution](../status/ISSUE_RESOLUTION_20260921.md). Earlier model rankings were retracted; old Git state and instructions are historical. The user now requires scoped commits and Graphify refreshes. Original text below is preserved as evidence.

**Read this file in full before doing or saying anything.**

Self-contained. Supersedes `AI_HANDOFF_2026-09-20_FULL_CONTEXT.md` (still accurate
for §2–§4 but its research conclusions are out of date). Everything below was
verified against the live repo, filesystem or running simulator — not recalled.

---

## 1. Project identity

Reproduce **Fortin et al., "UAV-Assisted Self-Supervised Terrain Awareness for
Off-Road Navigation" (ICRA 2025)** in the HERCULES simulator, extended with a
frozen-feature comparison (DINOv2 / DINOv3) against a ResNet18 baseline.

- **Lab:** SAFiR Lab. **Repo:** `/home/holetown/resource_aware_exploration`
- **Remote:** `git@github.com:mrknowZ/Resource_aware_robotics_SAFiR_Lab.git`
- **Git user:** `mrknowZ <alisherhaderi5@gmail.com>`
- **Sim:** UE 5.2.1 + Cosys-AirSim fork at `/home/holetown/hercules_ws/HERCULES`
- **Map:** `/Game/CityMapCalibrated`. **Vehicles:** `Husky1` (UGV), `Drone1` (UAV)

**Method:** the UAV flies nadir ahead of the UGV and photographs terrain the UGV
is about to cross. The UGV's IMU over that patch becomes the self-supervised
label. A vision model learns to predict roughness from the aerial image alone.

---

## 2. NON-NEGOTIABLE RULES — the user's standing instructions

1. **No fabricated or fixture data presented as real results.** A fabrication
   incident occurred 2026-09-17; evidence is quarantined at
   `_QUARANTINE_FABRICATED_DATA_20260917/` (656 MB, gitignored). **Do not
   delete it.** Guards `zero_variance`, `fixture`, `quarantine` are active in
   the import pipeline — do not disable them.
2. **Never delete anything without explicit confirmation.**
3. **No `git commit` / `git push` unless explicitly asked.**
4. **Never `git add -A`** — the repo has agent-scratch dirs. Stage by path.
5. **No AI attribution in commits or PRs.** No `Co-Authored-By: Claude`, no
   "Generated with Claude Code". Body only. Settled — do not ask again.
6. **Independently verify claims rather than taking them at face value** —
   including claims the user relays from another AI.
7. **Only start a capture when the user says the Husky is positioned.**
   Verbatim: *"i told you that i will place a huky and uav in place where i want
   to take the reults"*. Violated twice already.
8. **Every time you leave an experiment, restart the UAV follower.** Verbatim:
   *"everytime you leave the exprement make the drone to follow the husky ."*
9. **Autonomous driving IS authorized** — an earlier ban was explicitly revoked.

The user wants a research collaborator: evidence over guessing, root causes,
honest negative results, plain retraction when wrong.

---

## 3. Environment gotchas — THREE different Pythons

This bites immediately. There is no single working interpreter.

| Need | Interpreter |
|---|---|
| **AirSim RPC** (`hercules_cosysairsim`, `msgpackrpc`) | `/home/holetown/hercules_ws/herculesvenv/bin/python` |
| **matplotlib / plotting** | `/home/holetown/resource_aware_exploration/.venv-terrain/bin/python` (numpy 1.21 / mpl 3.5) |
| **ML pipeline, torch, dataset build** | system `python3` |

System `python3` has numpy 2.2, which the installed matplotlib **cannot import**.
`.venv-terrain` has no `msgpackrpc`. Always prepend:
`sys.path.append('/home/holetown/hercules_ws/HERCULES/PythonClient')` then
`import hercules_cosysairsim as airsim`.

**Checkpoints are named `best.pt`, not `checkpoint.pt`.**

---

## 4. Architecture facts that were expensive to learn

- **Dual RPC servers.** Multirotor on **41451** (`Drone1`), Car on **41452**
  (`Husky1`). Car-only calls exist only on 41452.
- **Per-vehicle pose origin.** `simGetVehiclePose` returns z relative to each
  vehicle's OWN spawn (`NedTransform.cpp:15-19`). Common ground:
  `AGL = husky_z + offset - drone_z`, `offset = spawn_h - spawn_d` (= **+1.0**
  here: Husky1.Z=0, Drone1.Z=-1.0).
- **NED: +Z is DOWN.** Height above sensor = `-z`.
- **Mz** = `ln(1 + bandpower(Welch PSD of a_z, 1–30 Hz))`. **Momega** = `||[wx,wy]||`.
- **Label window validity (strict).** For each sample the window is
  `±patch_size/(2·speed)`; **every** pose interval inside must satisfy
  `speed ∈ [0.3,1.5]`, `|yaw_rate| ≤ 0.2`, `dt ≤ 0.3 s`, and
  `max|v/speed − 1| ≤ max_speed_variation_fraction`. One bad interval kills the
  sample. At 0.86 m/s this needs **2.3 s of continuously valid motion**.
- **GIL.** IMU and pose logging MUST run as separate processes, never threads
  of the capture loop. As threads: 1469–3705 lost ticks; as a process: 0–5.
- **`simSetVehiclePose` does not zero velocity** (release from 0.5 m → ~500 m/s).
  Use `car.reset()`.
- **Cesium tiles:** frustum culling creates physics holes; ground height varies
  ~1.8 m with LOD. Tuning in `simulation/hercules/cesium/tune_tileset_streaming.py`
  (MSSE 32, culling off, `forbid_holes=True`).

---

## 5. The critical C++ fix — verify it still exists

Kinematics were computed **twice per frame**, killing gyro *and* accelerometer.
**Every capture before this fix is label-invalid.** `PawnSimApi.cpp:558-560`:

```cpp
extern CORE_API uint64 GFrameCounter;   // line 19
if (last_kinematics_frame_ == GFrameCounter)
    return;
last_kinematics_frame_ = GFrameCounter;
```

Present in **both** trees (verified):
- `/home/holetown/hercules_ws/HERCULES/Unreal/Plugins/AirSim/Source/PawnSimApi.cpp`
- `/home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Plugins/AirSim/Source/PawnSimApi.cpp`

Also: `SkidVehiclePawnApi.cpp` (HEAD control restored), `SkidWheel.cpp`
(`SuspensionMaxRaise/Drop = 1.0f`, `SpringRate = 100.0f`).

**These trees are NOT version-controlled in this repo.** If the UE project is
rebuilt, re-apply them. Check this before trusting any new capture.

---

## 6. THE CURRENT RESEARCH PICTURE — read this before proposing work

Three findings from 2026-09-21, in the order they were established. Each
overturned the previous plan.

### 6.1 Capture yield is governed by pose-logger dropouts
`results/20260921_capture_yield_diagnosis/RESULTS.md`

Of 37 captures, 15 have the full-rate 333.3 Hz IMU; 11 pass preflight; 10
import; **only 4 yield any samples**. Perfect separation: **every capture with
zero pose gaps yields; every capture with any gaps yields ≤13.**

One dropout invalidates every window overlapping it (~2.3 s). A capture can
drive cleanly at 0.86 m/s, pure GO, and still yield **zero** because its longest
uninterrupted stretch is 1.7 s against the 2.3 s required. It is a cliff.

**A logger change at ~20:12 on 2026-09-20 fixed it** — every capture after has
an identical metronomic stream: 920 rows / 183.8 s / 5.005 Hz / 0 gaps. **What
changed was never recorded and is still unidentified.** Recover it from shell
history if it still exists; it is the single most valuable unlogged change.

Two hypotheses tested and **refuted**: sampling-rate dependence (decimating
8→4 Hz changed nothing), and ESCAPE manoeuvres (only 1 of 6 zero-yield captures
has any).

### 6.2 Expanded dataset: 167 samples at a stricter threshold
`results/20260921_wp5_expanded_dataset/` · `experiments/20260921_wp5_expanded_dataset/experiment.md`

4 captures blocked only by IMU jitter were recovered **non-destructively**
(shadow dirs with symlinked PNGs so `trim_to_clean_segment.py`'s `shutil.move`
relocates a symlink; originals verified intact). Result:

| `max_speed_variation_fraction` | samples |
|---|---|
| 0.15 (paper) | 42 |
| **0.20 (now used)** | **167** |
| 0.25 (previously used) | 273 |

**More data at a stricter threshold than the published 125 @ 0.25.** Worst
point's share of squared error fell 61.6 % → 20.6 %. Splits are run-level
(104/23/40) with the global max in train → `outside_training_label_range: 0`.

**3 models × 3 seeds, held-out n=40:**

| model | RMSE | MAE | Spearman | spread ÷ target |
|---|---|---|---|---|
| constant | 0.3017 | 0.1453 | — | 0 |
| DINOv2 | 0.2879 ± 0.0059 | 0.1672 | +0.174 | 0.09 |
| DINOv3 | 0.2914 ± 0.0013 | 0.1836 | −0.085 | 0.09 |
| ResNet18 (random init) | 0.3305 ± 0.0268 | 0.2088 | −0.052 | 0.37 |

DINO beats the constant on RMSE in 3/3 seeds (DINOv3 p=0.0051). **Reported as a
negative result anyway**: no model beats the constant on MAE; predictions carry
~9 % of target spread; rank correlation ~0; and no model separates two test runs
differing **5×** in true mean Mz (4/9 correct = coin flip). The RMSE margin is
calibration — train mean 0.0554 vs test mean 0.1440 — not terrain awareness.

Genuine finding: **frozen DINO is ~20× more seed-stable than scratch ResNet18.**

### 6.3 The imagery contains no terrain information — and cannot be fixed by settings
`results/20260921_aerial_imagery_has_no_signal/RESULTS.md` + `SOLUTION_ATTEMPT.md`

The 8 smoothest (Mz≈0) and 8 roughest (Mz up to 1.34) patches are **visually
identical** featureless blur. Median Laplacian variance **1.9e-05**; natural
texture is 1e-3–1e-2.

**Live tests against the running sim, all negative:**
- **Altitude sweep** (10→2.5 m, XY fixed, 6 s settle, same 2 m ground footprint):
  4× descent buys **1.27×** detail. Native-resolution detail *falls* (1.39e-05 →
  6.39e-06) — magnifying a texture with no finer data.
- **Lower MSSE: refuted by the sweep.** Cesium refines when SSE > MSSE and
  SSE ∝ 1/distance, so 10→2.5 m **is** MSSE 32→8. Same experiment. (Also cannot
  be set live: the tuning script needs `EditorLevelLibrary`, sim runs `-game`.)
- **Power spectrum** at 2.25 mm/px: **90 % of power above 1.15 m**, 99 % above
  0.38 m. Sampled at 2.25 mm, nothing below ~0.4 m. **A 2 m patch spans ~2
  texture features.**
- **Control:** same frame, same camera, 9 mm/px — Husky body (UE mesh)
  **1.03e-02** vs Cesium pavement **2–8e-06**. **The Husky resolves 2196×
  sharper than the ground it stands on.** Camera and pipeline are sound; the
  tiles are the sole cause.

**Tile streaming settings cannot fix this** — they control how fast/many tiles
load, not their resolution.

### 6.4 What DOES work in this map: colour, not texture

The user has decided to **stay in this environment**. At ~0.4–1 m effective
resolution terrain *class* is still visible, and it carries signal:

| model | Spearman ρ | MAE | RMSE |
|---|---|---|---|
| **ridge on 7 colour features** | **+0.347** | **0.1468** | 0.3000 |
| DINOv2 | +0.174 | 0.1672 | 0.2879 |
| DINOv3 | −0.085 | 0.1836 | 0.2914 |
| ResNet18 | −0.052 | 0.2088 | 0.3305 |
| constant | — | 0.1453 | 0.3017 |

**A 7-feature linear model beats all three deep models on rank correlation** —
double DINOv2 — and is the only one matching the constant's MAE. Features: mean
R/G/B, greenness `g-(r+b)/2`, brightness, colour spread, overall std. Greenness
alone gives ρ = −0.358. Vegetation patches: median Mz 0.0033 vs 0.0138 elsewhere.

The deep models fail because a 64×64 crop of 2 m is nearly featureless — they
hunt texture that isn't there and miss the colour that is.

---

## 7. The agreed plan (user chose to stay in this map)

1. **Add a context window — biggest lever, smallest change.** The input image
   currently covers exactly the 2 m patch. Make it cover ~8 m centred on the
   same patch so the network sees terrain boundaries. **The label does not
   change.** ~2 lines: add `image_context_m` to the config and pass it at
   `ml/aerial_features/pipeline.py:214` (`aligned_patch(...)`); the label's
   `alpha` at `pipeline.py:189` keeps using `patch_size_m`. No deviation to defend.
2. **Capture across terrain boundaries** — drive pavement→grass→pavement so
   class variation exists in train *and* test. Needs the user to position the
   Husky (rule §2.7).
3. **Report the colour ridge as the baseline to beat.** A DINO result that does
   not beat ρ=+0.347 is not a result.

**Open question worth resolving first:** vegetation shows *lower* Mz than
pavement, which is backwards. Either genuine (flat lawn vs seamed pavement with
curbs) or the homography is placing patches off from where the wheels were —
a real bug worth finding before collecting more data.

---

## 8. Tooling inventory

| Script | Purpose |
|---|---|
| `scripts/autonomous_avoid_capture.py` | Main capture driver (LiDAR+camera avoidance) |
| `scripts/imu_logger.py` | IMU+pose logger — **own process** (§4) |
| `scripts/reactive_nav.py` | Sector/VFH navigator |
| `scripts/drone_follow.py` | UAV follower — use for rule §2.8 |
| `scripts/record_human_drive.py` | Passive recorder, never touches controls |
| `scripts/trim_to_clean_segment.py` | Trim to longest gap-free IMU segment (backs up `.fulltake`) |
| `scripts/import_scripted_capture.py` | Rebase pose by `ground_ned_z`, call `hercules_import.convert()`; `--preflight-only` is safe/read-only |
| `scripts/plot_wp5_comparison.py` | Figures for the 125-sample run |
| `scripts/plot_wp5_expanded.py` | Figures for the 167-sample 3-seed run (**needs `.venv-terrain`**) |
| `scripts/resource_dashboard.py` | Live dashboard, port 8760 — **uncommitted** |
| `scripts/spawn_guard.py` | **Untested live — do not trust** |

**Pipeline:** `import_scripted_capture.py <capture> <staging> <output> --run-id
… --split …` → `run_manifest.json` + `config.json`; then
`python3 -m ml.aerial_features.pipeline <config> <out>` builds `dataset.json`.
Manifest paths resolve **relative to the config file's directory**. One config
can list many runs, each with its own `split`.

**Training:** `python3 -m ml.{traversability.baseline,dinov2.regressor,dinov3.regressor}
{train,evaluate} <dataset.json> <out> --metric Mz --epochs 40 --seed N --device cpu`
(evaluate takes `--checkpoint <train_dir>/best.pt`; it **refuses an existing
output dir**). ~2 min/run for ResNet18 on CPU.

**Weights:** DINOv2 at `~/.cache/aerial_demo/`; DINOv3 in the HF cache
(`facebook/dinov3-vits16-pretrain-lvd1689m`). **No pretrained ResNet18 is
cached** — that is why the baseline is random-init and not faithful.

---

## 9. Git state

`main` = `origin/main` = **`b632193`**, 24 commits, Git LFS (498 objects, 2.1 GB).

On 2026-09-20 AI-attribution trailers were stripped from 6 commits by rebuilding
the chain with `git commit-tree` (not `filter-branch`), so no working tree was
checked out and LFS objects were never touched. Verified identical trees,
authorship and dates before moving the branch. Old history is on the local-only
branch **`backup/pre-attribution-rewrite-20260920`** — **do not delete without
asking** (rule §2.2). Three local `worktree-agent-*` branches still point into
the old chain; local only.

**Uncommitted (nothing from 2026-09-21 is committed):**
```
 M start_hercules.sh
?? docs/handoffs/AI_HANDOFF_2026-09-20_FULL_CONTEXT.md
?? docs/handoffs/AI_HANDOFF_2026-09-21_FULL_CONTEXT.md
?? experiments/20260921_wp5_expanded_dataset/
?? results/20260921_{capture_yield_diagnosis,wp5_expanded_dataset,aerial_imagery_has_no_signal}/
?? scripts/plot_wp5_expanded.py  scripts/resource_dashboard.py
?? run_capture.sh run_final_capture.sh run_fixture.py start_rviz.sh
?? scratch/ tmp_eval/ tmp_fixture/ tmp_train/
```

`.gitignore` ignores all `experiments/*_capture/` (54 dirs, 16 GB) and
re-includes only the three backing the published splits.

---

## 10. Mistakes already made — do not repeat

Mechanical: kinematics double-call (§5) · wall-clock IMU timestamps (use
`s.time_stamp`) · GIL starving loggers · pose logged in main loop ·
`forward_clearance` using x not euclidean range · ground returns as obstacles ·
LiDAR self-hits at x=0.425 · drone spin (fix: explicit `YawMode(False,0.0)`) ·
drone rotors dead when embedded in terrain · drone control tied to image tick.

Judgment — these matter more:
- **Asserted an `unreal.Rotator` argument-order bug without verifying.** Engine
  source `NoExportTypes.h:773-777` shows Pitch,Yaw,Roll. Wrong; retracted.
- **Index-based lead comparison** reported mean 66.6 m when the time-matched
  truth was 2.8 m — **three runs called failures were good**.
- **Started captures before the user positioned the Husky — twice.**
- **Ran a decimation test on a capture where the robot never moved** (0.001 m/s),
  drawing a conclusion from an invalid experiment. Check the data is suitable
  *before* testing a hypothesis on it.
- **Used `pkill -f`, which matched its own command line and killed the shell**
  (exit 144). Documented in the previous handoff — and then repeated. **Use
  PID-based kills.**
- **Patched a constant in `drone_follow.py` but not in the capture script.**

Refuted, do not retry: spawn height fixes falling-through-world (Z=54 → z 3148,
speeds 5.5e22, SIGSEGV).

---

## 11. Current live state (2026-09-21)

- **UE running** (`-game`) on `/Game/CityMapCalibrated`; RPC 41451 + 41452 open.
- **`drone_follow.py --agl 10.0` running**, converged: ~10.1 m AGL, yaw_err ≈0.
- **Husky1 stationary** at `(257.20, 81.96, -4.12)`, speed 0.000 — untouched.
- Drone XY during the altitude sweep was `(252.02, 83.72)`; husky ground z
  `-4.12`, offset `+1.00`.

---

## 12. First moves in a new session

1. `git status`; confirm `main == origin/main`.
2. Confirm the `GFrameCounter` guard still exists in **both** C++ trees (§5) —
   if the project was rebuilt it may be gone, silently invalidating new captures.
3. Read §6 before proposing any research step. The dataset-size story is
   **settled and superseded**: the binding constraint is the imagery.
4. Ask the user what to work on, and **wait** — especially before any capture
   (rule §2.7).

## 13. Memory files in effect

`/home/holetown/.claude/projects/-home-holetown-resource-aware-exploration/memory/`
- `active-task-uav-terrain-awareness.md`
- `cesium-for-unreal-linux.md`
- `feedback-uav-follow-after-capture.md` — rules §2.7, §2.8
- `feedback-no-ai-attribution-in-commits.md` — rule §2.5
