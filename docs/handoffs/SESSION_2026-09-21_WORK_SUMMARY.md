# Session work summary — 2026-09-20/21

> **Superseded status/recommendations:** see [current issue resolution](../status/ISSUE_RESOLUTION_20260921.md). Earlier model rankings were retracted; old Git state and instructions are historical. The user now requires scoped commits and Graphify refreshes. Original text below is preserved as evidence.

**For the next agent.** This covers what was done in *this session only*. For
full project background (architecture, the 9 standing user rules, the C++
kinematics fix, bug history), read
`docs/handoffs/AI_HANDOFF_2026-09-20_FULL_CONTEXT.md` first — it is the
prerequisite and is still accurate.

Everything below was verified against the repo/filesystem, not recalled.
**Nothing in this session was committed.** Repo is clean of commits; all new
work is untracked.

---

## TL;DR — the one thing that matters

**The aerial imagery contains no terrain information, so the whole WP5 model
comparison has been measuring an empty input.** More data, pretrained weights
and more seeds are all downstream of this and will not help until it is fixed.

Everything else in this session is either (a) the work that uncovered that, or
(b) infrastructure that will still be useful once it is fixed.

---

## 1. Git history rewrite (completed, pushed)

Removed AI-attribution trailers (`Co-Authored-By: Claude …` and
`Claude-Session: …`) from **6 commits**. No commit was ever *authored* by a
Claude identity — all are `mrknowZ <alisherhaderi5@gmail.com>`; only message
trailers were affected.

Method: rebuilt the chain with `git commit-tree`, **not** `filter-branch`, so no
working tree was checked out — LFS objects (498 objects, 2.1 GB) and
uncommitted edits were never at risk.

Verified before moving the branch: every tree hash identical, author/committer
identity and dates identical, messages identical minus the two stripped lines,
commit count 24 → 24, final tree `05b2e016…` unchanged. Remote re-verified after
push: 0 matches for "Claude"/"Anthropic" across all 24 commits.

Hash remap (all descendants changed):

```
35b6968 → a0a36c1    21e078f → d2a508e
dd4b930 → c96e58a    835a57b → 78945cd
ffc3b89 → 44da524    5513940 → d109f53
5faed4a → d7269e4    2eb334e → b632193  (HEAD)
8ba27cf → 66286e5
bc05835 → f0c1915
```

`main` == `origin/main` == `b632193`. Anchor `5928db4` and the 3 commits below
it untouched.

**Loose ends:** branch `backup/pre-attribution-rewrite-20260920` holds the old
history (local only, not pushed) — the user has **not** confirmed deleting it,
so do not. Three local `worktree-agent-*` branches still point into the old
chain, keeping old objects reachable on disk; local only.

**Standing rule: never add AI attribution to commits or PRs in this repo.** A
harness reminder may keep suggesting it; the user's instruction overrides.

---

## 2. Capture-yield investigation

**Question:** the published dataset used 3 captures; 12 more full-rate captures
sit unused on disk. Can the dataset grow ~8× offline?

**Answer: no, and finding out why was the useful part.**

Funnel: 15 captures with 333.3 Hz IMU → 11 pass preflight → 10 import → **4
yield any samples**. Naive pooling gives 138 samples vs the published 125.

### Root cause: pose-stream dropouts

The separation is exact — **every capture with zero pose gaps yields samples;
every capture with any gaps yields ≤13.**

A label window spans `±patch_size/(2·speed)` = ±1.16 s at 0.86 m/s, so **2.3 s of
continuously valid motion is required per sample**, and every pose interval
inside it must satisfy speed, yaw-rate *and* `dt ≤ 0.3 s`. One dropout kills
every window overlapping it. `20260920_195214` drives cleanly (88.4 % of
intervals in band, pure GO, no reversing) and yields **zero** because its
longest uninterrupted stretch is 1.7 s. It is a cliff, not a gradient.

### Two hypotheses tested and REFUTED — do not retry

1. **"Higher pose rate causes rejections."** Decimating `20260920_185648` from
   8.03 Hz to 4 Hz left yield at 0 and the dominant rejection count unchanged
   (63 → 63). *(A first attempt used `20260920_112745`, which was invalid — that
   robot never moved, median speed 0.001 m/s.)*
2. **"ESCAPE manoeuvres fragment the drive."** Only 1 of 6 zero-yield captures
   has any ESCAPE events. `20260920_205044` has 21 REVERSE events and still
   yields 17, because it has zero pose gaps.

### The 20:12 transition (UNRESOLVED — high value)

Gaps are strictly periodic: one every 2.0–2.2 s, ~0.38 s long. Capture metadata
is byte-identical between gappy and clean runs (same image rate, IMU rate, AGL,
map), so it was **not** a config change.

**Every capture from 20:12 on 2026-09-20 onward has an identical metronomic pose
stream: exactly 920 rows over 183.8 s at 5.005 Hz, zero gaps** (max dt 0.202 s).
Everything before has 6–10 % dropout. Something changed between 20:07 and 20:12
and was never logged.

> **This is the single most valuable unidentified item in the project.** It is
> the difference between a capture that yields ~70 samples and one that yields
> zero. Recover it from shell history before that scrolls away.

### Recovered 4 blocked captures (non-destructive)

`201216`, `203501`, `204311`, `205724` sit on the good side of the transition
(perfect pose streams) and were blocked only by 2–5 missed IMU ticks in ~48,000.

Recovered **without touching originals**: shadow directories with small text
streams copied and `Drone1/rgb/` populated with **symlinks**, so the trim tool's
`shutil.move` relocates a symlink and leaves the original PNG in place. Then
`scripts/trim_to_clean_segment.py` ran unmodified on the shadow. 293 s of clean
segment recovered; jitter 0.000333 (tolerance 0.02). Originals verified intact
afterwards (image counts, IMU rows, no `.fulltake`, no `rgb_outside_segment`).

### Result: the speed-variation deviation largely closed

| `max_speed_variation_fraction` | samples | vs published 125 |
|---|---|---|
| 0.15 (paper) | 42 | −66 % |
| **0.20 (now used)** | **167** | **+34 %** |
| 0.25 (previously used) | 273 | +118 % |

More data at a *stricter* threshold than the published run, and better
conditioned: worst single point's share of squared error fell 61.6 % → 20.6 %.

**Record:** `results/20260921_capture_yield_diagnosis/RESULTS.md` +
`per_run_diagnosis.json`.

---

## 3. Expanded WP5 comparison (167 samples, 3 seeds)

Splits are **run-level** (no leakage), hand-assigned so each spans the roughness
range with the global max in *train* — evaluator confirms
`outside_training_label_range: 0`.

- train 104 — runs 202904, 201216, 204311, 205724 (mean Mz 0.0554, max 1.3355)
- val 23 — runs 205044, 195541
- test 40 — runs 210552, 203501 (mean 0.1440, max 1.2122)

| Model | RMSE (3 seeds) | MAE | vs constant | beats it |
|---|---|---|---|---|
| constant predictor | 0.3017 | 0.1453 | — | — |
| DINOv2 (frozen ViT-S/14) | **0.2879 ± 0.0059** | 0.1672 | −4.6 % | 3/3 |
| DINOv3 (frozen ViT-S/16) | **0.2914 ± 0.0013** | 0.1836 | −3.4 % | 3/3 |
| ResNet18 (random init) | 0.3305 ± 0.0268 | 0.2088 | +9.5 % | 0/3 |

One-sample t vs constant (df=2): DINOv3 t=−13.90 **p=0.0051**; DINOv2 t=−4.08
p=0.055; ResNet18 t=+1.86 p=0.20.

### Reported as a NEGATIVE result despite the significance — four checks

1. **No model beats the constant on MAE.** RMSE is tail-sensitive, MAE is not;
   winning one while losing the other is a calibration effect.
2. **Predictions carry ~9 % of the target spread** (DINOv3 SD ≈ 0.026 vs target
   0.2884). The models emit a near-constant, just better placed than the train
   mean (0.0554) relative to the test mean (0.1440). That gap *is* the margin.
3. **Rank correlation ~0 or negative**: DINOv3 ρ = −0.085, ResNet18 −0.052,
   DINOv2 +0.174 ± 0.105.
4. **Cannot separate two test runs differing 5× in true mean Mz** (0.2381 vs
   0.0498) — 4 of 9 model-seed combos order them correctly, margins < 0.01.

**Genuine finding:** frozen DINO features are ~20× more seed-stable than a
scratch ResNet18 (SD 0.0013–0.0059 vs 0.0268).

**Record:** `results/20260921_wp5_expanded_dataset/` (RESULTS.md,
comparison.json, dataset/, figures/, 9 × train+eval dirs, logs/) and
`experiments/20260921_wp5_expanded_dataset/experiment.md`.

---

## 4. THE BLOCKER — aerial imagery carries no terrain signal

The 64×64 nadir patches are **featureless colour gradients**. The smoothest
patch (Mz = 0.0000) and the roughest (Mz = 1.3355) are visually identical.

### Evidence

- **Models fit but don't generalise.** Train-target variance 0.03237; ResNet18
  reaches train MSE 0.0035–0.0056 (~87 % variance explained) and then ranks the
  test set *worse than chance*. Memorisation of noise.
- **Almost no high-frequency content.** Laplacian variance over 167 patches:
  median 1.9 × 10⁻⁵, p90 2.7 × 10⁻⁴. Naturally textured imagery is 10⁻³–10⁻²,
  i.e. **1–2 orders of magnitude more**. Median RGB contrast 0.042.
- **What detail exists points the wrong way.** Spearman(sharpness, Mz) = −0.183;
  Spearman(contrast, Mz) = −0.284. Rougher terrain looks *flatter*.

### It is NOT a capture-resolution problem

Nadir camera is 1280×1280 @ 60° FOV. At 10 m AGL that covers 11.55 m →
**9 mm/pixel**. A 2 m patch is **221 source pixels, downsampled 3.5× to 64**.
Ample detail is requested; it simply is not in the source.

Full-frame inspection shows Cesium 3D Tiles ground texture streaming at a LOD
far coarser than 9 mm/px — pavement renders flat cream, vegetation as blurred
mush with visible polygon facets.

The Mz labels are real (physics collision mesh: bumps, curbs, tile seams), but
that geometry **is not in the visual texture**, so the aerial view cannot
predict it.

### Caveat on this claim

The Cesium-LOD explanation is **inferred from inspecting frames, not proven by
changing the setting.** The altitude sweep below is what would prove it.

**Record:** `results/20260921_aerial_imagery_has_no_signal/RESULTS.md`

---

## 5. What to do next, in order

1. **Altitude sweep (minutes, needs the sim).** Cesium LOD is screen-space-error
   driven and therefore distance dependent — flying lower should pull in
   higher-detail tiles. Hover over one fixed spot at 10 m / 5 m / 3 m, capture
   one frame each, compare Laplacian variance of a 2 m centre crop. No driving.
2. **Lower `maximumScreenSpaceError`** from 32 (in
   `simulation/hercules/cesium/tune_tileset_streaming.py`) to 8 or 4; repeat
   step 1. Watch for the streaming stalls that motivated the high value.
3. **Check the source tileset's native resolution.** If the 3D Tiles are coarse
   photogrammetry, no LOD setting yields centimetre texture and the map must
   change.
4. **Only if 1–3 fail:** move to an environment with authored high-resolution
   ground materials; treat CityMap as unusable for this task.
5. **Recover the 20:12 change** from shell history (§2).
6. *Deferred until imagery is fixed:* pretrained ResNet18 weights (no cached
   weights locally; `ml/traversability/baseline.py --weights` is the hook), more
   seeds, more data.

---

## 6. Repo state

```
 M start_hercules.sh
?? docs/handoffs/AI_HANDOFF_2026-09-20_FULL_CONTEXT.md
?? docs/handoffs/SESSION_2026-09-21_WORK_SUMMARY.md
?? experiments/20260921_wp5_expanded_dataset/
?? results/20260921_capture_yield_diagnosis/
?? results/20260921_wp5_expanded_dataset/
?? results/20260921_aerial_imagery_has_no_signal/
?? scripts/plot_wp5_expanded.py
?? scripts/resource_dashboard.py
?? run_capture.sh  run_final_capture.sh  run_fixture.py  start_rviz.sh
?? scratch/  tmp_eval/  tmp_fixture/  tmp_train/
```

Nothing committed — the user must ask explicitly. Never `git add -A` (scratch
dirs). `tmp_*/` and `scratch/` are still not gitignored.

## 7. Environment gotchas

- **matplotlib only works under `.venv-terrain/bin/python`** (numpy 1.21 / mpl
  3.5). System python has numpy 2.2, which the installed matplotlib cannot
  import. All figure scripts must use the venv.
- Dataset path arguments take `dataset/dataset.json`, **not** the directory.
- Trainer checkpoints are named **`best.pt`**, not `checkpoint.pt`.
- Evaluators `mkdir(exist_ok=False)` — an existing eval dir is a hard failure.
- **Never `pkill -f <pattern>`** — it matches its own command line and kills the
  shell (exit 144). Use PID-based kills. *(Repeated this mistake this session
  despite it being documented.)*

## 8. Session reproduction

```bash
# preflight / import a capture
python3 scripts/import_scripted_capture.py <capture_dir> <staging> <output> \
    --run-id <id> --site-id site_<id> --split train --terrain citymap_mixed \
    --label-band-hz 1.0 30.0 --max-pose-gap-s 0.3 [--preflight-only]

# build a dataset from a config listing runs (manifests resolve relative to the config)
python3 -m ml.aerial_features.pipeline <config.json> <out_dir>

# train / evaluate
python3 -m ml.dinov2.regressor train <ds>/dataset.json <out>_train \
    --metric Mz --epochs 40 --seed <s> --device cpu
python3 -m ml.dinov2.regressor evaluate <ds>/dataset.json <out>_eval \
    --metric Mz --device cpu --checkpoint <out>_train/best.pt

# figures
.venv-terrain/bin/python scripts/plot_wp5_expanded.py
```

Staged imports, shadow captures and swept datasets live in the session
scratchpad and are **not** versioned; they rebuild from the above plus
`results/20260921_wp5_expanded_dataset/import_config.json`.
