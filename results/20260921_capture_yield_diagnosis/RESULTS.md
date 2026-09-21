# Why pooling the archived captures does not grow the dataset

Date: 2026-09-21. Offline analysis — no simulator was run.
Inputs: the 15 archived `*_autonomous_avoid_capture` runs carrying the
full-rate (333.3 Hz) IMU, i.e. every capture recorded after the `GFrameCounter`
kinematics fix.

## Question

The published WP5 dataset (125 patches) was built from 3 captures. Twelve more
full-rate captures sit on disk unused. Can the dataset be grown ~8× at zero
simulator cost by importing them?

## Answer

**Not by importing them as they stand** — that gives 138 samples instead of 125,
a 10 % gain. Six of the ten importable captures yield *exactly zero*, and the
reason is a single measurable defect, not driving style.

**But once that defect was identified, 4 further captures were recoverable**,
and the dataset went to **273 samples** (svf 0.25) or **167** (svf 0.20) — still
with no simulator time and no modification of any original capture.

## Funnel

| stage | count |
|---|---|
| captures with 333.3 Hz IMU | 15 |
| pass import preflight | 11 |
| import successfully | 10 |
| yield ≥ 1 sample | **4** |
| yield ≥ 15 samples | **3** |

- 4 blocked at preflight on IMU jitter (`max|dt/median-1| = 1.000` — one missed
  tick). These are the untrimmed captures; `scripts/trim_to_clean_segment.py`
  would likely recover them. Not attempted — it modifies capture files.
- 1 (`20260920_202039`) refused by the importer: a drone frame sat 1.01 m
  *below* the rebased ground plane. This is the known LOD ground-height
  variation; `ground_ned_z` is a single scalar and cannot track it. The guard
  behaved correctly.

## The controlling variable: pose-stream gaps

| run | kept | % clean intervals | pose gaps > 0.3 s | longest clean segment | median speed | events |
|---|---|---|---|---|---|---|
| 20260920_202904 | **73** | 100.0 % | **0** | 114.4 s | 0.862 | GO:415 |
| 20260920_210552 | **35** | 99.4 % | **0** | 70.2 s | 0.862 | GO:412 |
| 20260920_205044 | **17** | 98.8 % | **0** | 32.4 s | 0.865 | GO:388, REVERSE:21 |
| 20260920_195541 | 13 | 85.9 % | 42 | 10.2 s | 0.879 | GO:346, REVERSE:5 |
| 20260920_200748 | 0 | 81.1 % | 54 | 1.8 s | 0.870 | GO:408, REVERSE:2 |
| 20260920_195214 | 0 | 88.4 % | 75 | 1.7 s | 0.855 | GO:376 |
| 20260920_185648 | 0 | 87.8 % | 77 | 4.5 s | 0.862 | GO:535, ESCAPE:86 |
| 20260920_185315 | 0 | 24.7 % | 34 | 3.2 s | 1.940 | GO:363, REVERSE:64 |
| 20260920_112745 | 0 | 31.1 % | 32 | 3.4 s | 0.001 | GO:241, REVERSE:173 |
| 20260920_113059 | 0 | 0.0 % | 31 | 0.0 s | 0.000 | GO:133, REVERSE:168 |

**The separation is exact: every capture with zero pose gaps yields samples;
every capture with any pose gaps yields 13 or fewer.**

### Why one dropout is so expensive

A label window spans `±patch_size/(2·speed)` — at 0.86 m/s that is ±1.16 s, so
**2.3 s of continuously valid motion is required per sample**. Every pose
interval inside the window must satisfy speed, yaw-rate *and* `dt ≤ 0.3 s`.

A single dropout therefore invalidates every window overlapping it — about
2.3 s of drive, roughly 2 samples. At 75 dropouts a 115 s capture has no
surviving window at all. This is why `20260920_195214` drives cleanly
(88.4 % of intervals in band, pure GO, no reversing) and still yields **zero**:
its longest uninterrupted stretch is 1.7 s, just below the 2.3 s threshold.

It is a cliff, not a gradient.

## Two hypotheses tested and refuted

1. **"Higher pose rate causes rejections."** Every 7–8 Hz capture yields zero
   while the 4.4–4.5 Hz ones yield well, suggesting the finite-difference
   velocity check resolves more jerk at finer sampling. **Refuted:** decimating
   `20260920_185648` from 8.03 Hz to 4 Hz left the yield at 0 and the dominant
   rejection count unchanged (63 → 63). The first attempt at this test used
   `20260920_112745`, which was invalid — that robot never moved
   (median speed 0.001 m/s).
2. **"Obstacle-avoidance ESCAPE manoeuvres fragment the drive."** **Refuted as
   the general cause:** only 1 of the 6 zero-yield captures has any ESCAPE
   events. `20260920_205044` has 21 REVERSE events and still yields 17 samples
   because it has zero pose gaps.

## The speed-variation deviation, quantified

Sweep on the 4 captures that drive continuously:

| `max_speed_variation_fraction` | samples |
|---|---|
| 0.10 | 1 |
| **0.15 (paper)** | **23** |
| 0.20 | 87 |
| **0.25 (used)** | **138** |
| 0.30 | 157 |

The deviation is what makes the dataset exist at all — the paper's 0.15 yields
23 samples from these captures. Yield also saturates past 0.25 (+14 % for 0.30
versus +59 % for 0.20→0.25), so 0.25 sits at the knee rather than being chosen
to maximise count. This does not make the deviation disappear; it means the
honest statement is *"the paper's threshold needs roughly 6× more clean driving
than this rig has produced so far."*

## Yield model for planning

From `20260920_202904`: 73 samples from 114.4 s of gap-free driving at
0.862 m/s. Sample spacing is 1 m, so **samples ≈ metres of gap-free driving**.

> **1000 samples ≈ 1000 m ≈ 19 minutes of continuous, gap-free driving.**

That is roughly 7–10 captures of 2–3 minutes each — achievable in one session,
*provided the pose stream is clean*.

## The pose-logger transition at 20:12

The gaps are **strictly periodic** — one every 2.0–2.2 s, each ~0.38 s long.
That is a blocking operation on a timer, not random jitter. Capture metadata is
byte-identical between a gappy and a clean run (same image rate, IMU rate, AGL,
map), so it was not a configuration change.

Checking the raw pose streams across the session locates the transition exactly:

| capture | pose rows | duration | rate | gaps > 0.3 s |
|---|---|---|---|---|
| 20260920_195214 | 1126 | 149.8 s | 7.515 Hz | 75 |
| 20260920_195541 | 702 | 149.9 s | 4.682 Hz | 60 |
| 20260920_200748 | 820 | 179.9 s | 4.558 Hz | 82 |
| **20260920_201216** | **920** | **183.8 s** | **5.005 Hz** | **0** |
| 20260920_202039 | 920 | 183.8 s | 5.005 Hz | 0 |
| 20260920_202904 | 920 | 183.8 s | 5.005 Hz | 0 |
| 20260920_203501 | 920 | 183.8 s | 5.005 Hz | 0 |
| 20260920_204311 | 920 | 183.8 s | 5.005 Hz | 0 |
| 20260920_205044 | 920 | 183.8 s | 5.005 Hz | 0 |
| 20260920_205724 | 920 | 183.8 s | 5.005 Hz | 0 |
| 20260920_210552 | 920 | 183.8 s | 5.005 Hz | 0 |

**Every capture from 20:12 onward has an identical, metronomic pose stream:
exactly 920 rows over 183.8 s at 5.005 Hz, zero gaps** (max `dt` 0.202 s). The
change happened between 20:07 and 20:12 and was not recorded. It is the single
most valuable unlogged change in the session — *what* changed is still
unidentified and worth recovering from shell history before it is lost.

## Recovering the 4 preflight-blocked captures

`20260920_201216`, `203501`, `204311` and `205724` sit on the good side of that
transition — perfect pose streams — and were blocked *only* by IMU jitter from
2–5 missed ticks in ~48,000 samples.

They were recovered **without touching the originals**: each was copied to a
shadow directory with the small text streams duplicated and `Drone1/rgb/`
populated with *symlinks*, so the trim tool's `shutil.move` relocates a symlink
and leaves the original PNG in place. `scripts/trim_to_clean_segment.py` then
ran unmodified on the shadow.

| capture | missed ticks | clean segment | jitter after |
|---|---|---|---|
| 20260920_201216 | 2 | 83.9 s | 0.000333 |
| 20260920_203501 | 4 | 55.9 s | 0.000333 |
| 20260920_204311 | 5 | 98.1 s | 0.000333 |
| 20260920_205724 | 3 | 55.1 s | 0.000333 |

293 s of clean segment recovered; all four then imported successfully.
Originals verified intact afterwards (image counts, IMU rows, no `.fulltake`
files, no `rgb_outside_segment` directories created).

## Result

Pooled across the 8 runs that yield:

| `max_speed_variation_fraction` | samples | vs published 125 |
|---|---|---|
| 0.15 (paper) | 42 | −66 % |
| **0.20** | **167** | **+34 %** |
| 0.25 (previously used) | 273 | +118 % |

**This closes most of the deviation gap.** The published dataset needed 0.25 to
reach 125 samples; the expanded pool reaches 167 at the stricter **0.20**, which
is both closer to the paper and better conditioned:

| | published (125) | expanded (167, svf 0.20) |
|---|---|---|
| worst single point's share of squared error | 61.6 % | **20.6 %** |
| top-3 points' share | 83.5 % | **49.2 %** |
| max Mz | 0.4453 | 1.3355 |
| p90 Mz | 0.0373 | 0.1235 |

The larger Mz range also means `ln(1+x)` is finally doing real compression; at
the old magnitudes (median 0.0062) it was effectively inert.

## Recommended protocol change

The binding constraint is a **logging** defect, not a driving one. Before
spending simulator time:

1. **Add a live pose-gap check to the capture script** — abort or warn the moment
   `dt > 0.3 s` appears. The clean state is reachable; it simply was never
   verified per run.
2. **Recover what changed at ~20:12 on 2026-09-20** from shell history while it
   still exists.
3. Only then collect. Open terrain, continuous GO, no REVERSE/ESCAPE, steady
   ~0.86 m/s. Budget by the yield model above.

## Files

- `per_run_diagnosis.json` — per-run interval statistics, segment lengths, event counts
- Staged imports, shadow captures and swept datasets live in the session
  scratchpad and are not versioned; they are reproducible from
  `scripts/import_scripted_capture.py`, `scripts/trim_to_clean_segment.py` and
  `ml.aerial_features.pipeline`.
