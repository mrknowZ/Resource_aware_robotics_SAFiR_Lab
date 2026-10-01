# Outcome labels from existing simulator drives — Step 1 of the trajectory-outcome plan (2026-10-01)

**Question (the plan's Step 1 check):** in drives we already have, do speed loss (ΔV) and tilt differ between smooth,
fine gravel and coarse rock? Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md`; every step in `WORKLOG.md`.

**Answer (simulation only):**
- **Tilt: yes, clearly.** Per 2.5 m window, rock rocks the Husky 5.4° more in pitch and 4.4–4.7° more in roll than
  smooth ground, in both driving directions; fine gravel 1.0–1.4° more. This passes the rule fixed beforehand (≥ 1°,
  interval excluding 0).
- **Mean speed: only a little.** On uphill drives, where the speed controller behaves, rock lowers the mean speed by
  2.2 % [0.5, 4.2]; gravel shows no reliable change. That is **below the 5 % rule fixed beforehand.** The pooled data
  seem to show 15 % ([9.8, 20.9] %), but that comes from an **artifact**: on the downhill half of the lane, smooth ground
  overspeeds to 1.10–1.25× the reference because the simulated speed controller never brakes (below).
- **Speed dips (exploratory, chosen after seeing the speed plot):** on uphill drives, the lowest 1 s speed in a rock
  window is 0.780 vs 0.856 m/s on smooth (−0.075 [−0.119, −0.045] m/s), and the speed fluctuates 4× more (sd 0.036 vs
  0.009 m/s). Rock makes the robot stumble rather than slow down on average.
- **Time: failure dominates.** In the drive test, 1 of 4 straight drives through rock stalled after 8.4 m. The 3
  completed straight drives took 36.3–40.9 s for 33.2–33.6 m (0.5 s early to 3.6 s late against length ÷ 0.9 m/s);
  the 3 planned detours took 44.5–45.1 s for 40.4–40.5 m, within 0.4 s of their nominal time, and none stalled.

![summary](outcomes_summary.png)

## What this changes in the plan
1. **Step 2 must give the simulated speed controller a brake** (the Jackal's motor controllers can brake) and log
   reference, throttle, steering and brake at every control step. Otherwise downhill overspeed is learned as a terrain
   effect, and terrain resistance that the controller absorbs with throttle stays invisible.
2. **Step 3 needs fixed-throttle drives and slopes**, as the plan expected (§4.3): with a closed speed loop, mean speed
   says little about terrain here.
3. **"Completed or stalled" becomes an explicit output** next to time. In these drives it carries more of the time
   cost than steady slowdown does.
4. Speed dips and speed fluctuation are candidate per-segment labels for Step 4 (exploratory here).

## Setup
- **Drives:** 22 BEV drives of 2026-10-01 (14 on layout seed 0, 8 on seed 1; straight lanes N 13.5 ↔ 44.5, three 8 m
  strips with 2 m gaps, 0.9 m/s, PI throttle kp 0.55 ki 0.3) and the 7 final drives of the 2026-09-30 cost-map drive
  test (layout `track_rebuild2`, 4 straight, 3 planned). Inputs fixed before computing (`WORKLOG.md` step 1).
- **Labels:** `scripts/trajectory_outcomes.py` (tests `scripts/tests/test_trajectory_outcomes.py`, 9 pass): 2.5 m
  windows of driven distance from motion start; window time from when the track distance reaches each boundary;
  **no speed gates** (slow and stalled windows kept); Mz by `check_capture.segment_stats` (1–15 Hz); tilt from the pose
  quaternions (≈ 5 Hz); surface from the layout at the window's start, middle and end. 286 windows (BEV), 95 (drive test).
- **Statistics:** cruise windows only (first, last and stall windows excluded); mean per surface with a 95 % cluster
  bootstrap by drive (5000 resamples). The split by direction was **decided after** seeing the pooled result
  (`by_direction.py`), to separate the controller artifact from terrain.

## Results

**Uphill (southbound) drives, 11 drives** — mean [95 % CI], difference against smooth (`by_direction.json`):

| | smooth | fine gravel | coarse rock |
|---|---|---|---|
| speed ratio v_real / v_ref | 0.968 | 0.962 (−0.007 [−0.016, +0.001]) | 0.946 (**−0.022 [−0.042, −0.005]**) |
| lowest 1 s speed (m/s) | 0.856 | 0.841 (−0.014 [−0.021, −0.008]) | 0.780 (**−0.075 [−0.119, −0.045]**) |
| speed sd within window (m/s) | 0.009 | 0.014 (+0.006 [+0.004, +0.008]) | 0.036 (**+0.028 [+0.020, +0.039]**) |
| pitch range (°) | 2.76 | 4.21 (+1.44 [+0.67, +2.22]) | 8.20 (**+5.44 [+4.37, +6.52]**) |
| roll range (°) | 2.28 | 3.30 (+1.03 [+0.44, +1.60]) | 6.67 (**+4.40 [+3.18, +5.67]**) |
| Mz (sanity) | 0.007 | 0.851 | 1.738 |

**Downhill-on-N 25–43 (northbound) drives, 11 drives:** speed ratio smooth **1.247**, gravel 0.966, rock 0.963; pitch
range 3.08 / 4.47 / 8.45°, roll range 1.90 / 3.02 / 6.59°. **Pooled** (both directions, `bev/OUTCOMES.md`): speed ratio
1.107 / 0.964 / 0.954; rock − smooth −0.153 [−0.209, −0.098].

**Drive test** (`drive_test/drives.csv`; nominal = length ÷ 0.9 m/s):

| drive | length (m) | time (s) | nominal (s) | outcome | max tilt (°) | Mz × m |
|---|---|---|---|---|---|---|
| straight01 | 33.2 | 36.3 | 36.8 | completed | 9.0 | 23.9 |
| straight03 | 8.4 | 17.7 | 9.4 | **stalled in rock** ("no progress: 0.02 m in 3 s at throttle 0.85") | 10.6 | 7.9 |
| straight05 | 33.3 | 37.9 | 37.0 | completed | 11.6 | 20.5 |
| straight07 | 33.6 | 40.9 | 37.4 | completed, 3.6 s late | 15.1 | 20.1 |
| planned02 | 40.5 | 45.1 | 45.0 | completed | 12.4 | 1.4 |
| planned04 | 40.4 | 44.5 | 44.9 | completed | 12.3 | 0.9 |
| planned06 | 40.4 | 44.6 | 44.8 | completed | 12.4 | 1.2 |

The detours avoid vibration (Mz × m 0.9–1.4 vs 20–24, the 2026-09-30 finding again with these windows) but reach a
higher maximum tilt (12.3–12.4° vs 9.0–11.6° for three of four straight drives) on the natural ground around the track:
risk and vibration are different outputs.

## Why smooth ground overspeeds northbound (diagnosis)
- **Where:** only smooth windows that follow gravel on northbound drives (speed ratio 1.247 ± 0.086, both layouts, at
  N 25–33 and N 35–43). Southbound smooth: 0.958–0.974. Gravel and rock on the same stretch northbound: 0.96–0.98
  (`BREAKDOWN.md`).
- **Slope:** the robot's signed pitch per strip (mean of both directions removes a ≈ −2° offset seen in both) gives a
  descent of ≈ 1.4–1.8° northward over N 25–43 and ≈ 0° over N 15–23; the pose height drops ≈ 0.45 m from N 19 to N 39.
- **Controller:** `scripts/drive_straight_capture.py` clips throttle at ≥ 0 (line 273) and sets the brake to 0 while
  driving (line 275). Downhill on low-resistance ground it can only coast; on gravel and rock the extra resistance
  absorbs the slope. Throttle is not logged, so "throttle ≈ 0 there" is inferred, not measured (Step 2 logs it).

## Sanity checks
- Mz orders smooth < gravel < rock (0.012 / 0.80 / 1.76 pooled), close to the BEV dataset's per-surface means
  (0.014 / 0.797 / 1.647) despite different windowing.
- Cross-track error does not differ between surfaces (max ≈ 0.5 m everywhere): the straight-line steering is not the cause.
- Nothing suspiciously uniform: speed ratios vary by direction and position exactly where slope and controller predict.

## Limits
- Simulation only (Husky, RA01 test track, one map); one reference speed (0.9 m/s); one controller without a brake.
- Pose ≈ 5 Hz: short tilt peaks can be missed; tilt is a rocking indicator here, far below any tip-over angle (the
  Husky's static tip angle is not known).
- No energy, LiDAR clearance or discovered-area labels in these captures (not logged); **the real-energy check of Step 1
  is blocked** until the session-1 tables (private release `field-outdoor-s1-20260926`) are downloaded.
- Speed-dip labels and the direction split were chosen after seeing the data (marked exploratory above).
- **Added after Step 2 (same day):** on the HERCULES Husky an exact-zero throttle tick is a hard stop (0.08–0.22 m/s
  within ≈ 0.1 s; `results/20261001_step2_brake_logging/`). The PI controller sends exactly 0 whenever its output
  drops to 0 (for example after a bounce), so some speed dips here may be controller events rather than terrain.
  Uphill, where the throttle stays high, this is less likely but cannot be excluded: these captures have no control log.

## Files
`WORKLOG.md` (every step) · `RESULTS.md` · `run.sh` (reproduces everything) · `bev/` and `drive_test/`
(`segments.csv` per window, `drives.csv` per drive, `outcomes.json`, `by_surface.json`, `OUTCOMES.md`) ·
`by_direction.py` → `by_direction.json` · `breakdown.py` → `breakdown.json`, `BREAKDOWN.md` · `make_figures.py` →
`outcomes_summary.png`.
