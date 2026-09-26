# Rural Australia `Example_01` — asphalt → gravel road test (first surface-linked vibration signal)

> **Correction 2 (2026-09-26): there is no gravel.** The "gravel road" is asphalt that renders pale only when viewed
> from >= ~50 m (far-distance level of detail). The drone captures at 20 m see dark asphalt on BOTH sections
> (compare `Drone1/rgb/9.650356.png` and `24.350425.png`). The vibration difference below is real, but it is
> between two road sections that look almost the same in the training images. See the end of this file.

**Date:** 2026-09-24 · **Engine:** UE 5.4.4, Play-In-Editor (the user pressed Play) · **Simulator:** HERCULES `ue54` @ `61a7a481`
**Run:** `experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture/` · **Survey:** `experiments/20260924_ra01_survey/C/` (copy: `survey_60m.png`)
**Drive:** heading −48.2° (north-west, along the road), 22 m at 0.9 m/s, drone put on station automatically at **20 m AGL** (±11.5 m footprint), 4 m lead.
**Code:** `drive_straight_capture.py` with automatic drone station (settle rule: < 1 m, < 0.35 m/s, < 3°) and the SIGTERM-ended IMU logger.

## Capture quality
Every gate passed: 60.1 genuine IMU updates/s; ground speed 0.852 m/s vs 0.86 reported; drone tilt p95 3.91°;
100 % of frames inside the 20 m ±30 % height band; Husky in 22 of 22 frames; 21.1 s of the 22 m drive usable.
The drone was on station in 1.5 s. The IMU logger stopped 2 s after the drive and wrote 10,726 rows, which
confirms the logger fix live.

## Vibration by surface (genuine IMU updates, resampled to 100 Hz; Mz = ln(1 + 1–15 Hz band power))

The boundary is about 8 m along the route (measured on the 60 m survey image, ±1 m).

| Segment | IMU updates | acc-z std (m/s²) | Mz | pitch-rate std (rad/s) | roll-rate std (rad/s) |
|---|---|---|---|---|---|
| asphalt 1–7 m | 417 | 0.022 | 0.00039 | 0.0072 | 0.0003 |
| gravel road 9–21 m | 834 | 0.086 | 0.00249 | 0.0245 | 0.0126 |

Mz in 2 m windows:

| 0–2* | 2–4 | 4–6 | 6–8 | 8–10 | 10–12 | 12–14 | 14–16 | 16–18 | 18–20 | 20–22* |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0068 | 0.00006 | 0.00026 | 0.00006 | 0.0016 | 0.0014 | 0.0001 | 0.0018 | 0.0027 | 0.0021 | 0.0299 |

\* start from standstill / final stop (the gravel-segment totals include 20–21 m, so they are slightly inflated).

## Interpretation
- **What:** the gravel road gives about 4× the vertical-acceleration std and about 6× the Mz of the asphalt *(corrected 2026-09-25: 3.8× with the dataset label method — see "Correction" below)*. In 5 of
  the 6 gravel windows between 8 and 20 m, Mz is above every asphalt window between 2 and 8 m. This is the first
  environment in this project where vibration visibly follows a surface that also looks different from above.
- **Magnitudes are small:** Mz is on the order of 10⁻³, far below Cesium values. The difference is relative, not
  large.
- **Not yet established:** this is one run with one transition, and surface is confounded with position and with
  time into the run. A reverse run (gravel → asphalt) and repeats on other stretches are needed before calling the
  effect real. It is also unknown whether the gravel difference comes from road-mesh geometry or from the landscape
  under it.

## Verdict
**Promising. Worth a small repeat round before a full dataset.** Next:
1. Drive the same stretch in reverse, and repeat both directions.
2. Add the red dirt beside the road and any rocky patch, to get more than two surface types.
3. If the difference holds across repeats, run the surface-type test (does surface type predict Mz better than the
   constant?) before building a full round.

## Correction (2026-09-25) — the Mz ratio depends on a Welch setting
The Mz values in this write-up came from an ad-hoc analysis: symmetric `np.hanning` window, fixed 128-sample
Welch segments. A first note added today said the dataset label code "gives ≤ 2 % differences". **That note was
wrong**: it compared only the window shape. A review found that the dataset labels (`compute_mz` →
`welch_psd`) use the default segment length min(256, n). With that default:

| Segment | Mz (original, Welch 128) | Mz (label default, Welch min(256, n)) | acc-z std |
|---|---|---|---|
| asphalt 1–7 m | 0.00039 | 0.00051 | 0.022 |
| gravel 9–21 m | 0.00249 | 0.00194 | 0.086 |
| **gravel / asphalt** | **6.4–6.6×** | **3.8×** | **3.8×** |

What still holds: gravel is rougher than asphalt with either setting. With the label default, all 6 gravel 2 m
windows (8–20 m) lie above every asphalt window (2–8 m). Windows that short are flagged as unreliable single-PSD
estimates. What changes: "≈ 6×" overstated the effect; **3.8×** is the figure consistent with the dataset labels.
Re-checks: `check_20260925_212541.json` (Welch 128) and `check_20260926_013725.json` (label default) in the capture
folder, produced by `scripts/check_capture.py`, which now uses the label default. It is still one run: a reverse
run and repeats are needed.

## Correction 2 (2026-09-26) — the "gravel" section is asphalt; the pale look is a far-distance rendering effect
- **What:** from the 60 m survey the north-west road section looks pale, like gravel. Every 20 m drone frame of
  this run shows dark asphalt on both sections: `Drone1/rgb/9.650356.png` (start, "asphalt") and
  `24.350425.png` (end, "gravel") both show dark asphalt with cracks, debris and a few potholes.
- **Evidence (small copies):** `evidence/spawn_check_40m.jpg`, `evidence/spawn_check_60m.jpg` (same spot, 40 m vs 60 m), `evidence/frame_20m_start_section.jpg`, `evidence/frame_20m_end_section.jpg` (this run's 20 m frames).
- **How it was found:** a 40 m photo of the same spot (`experiments/20260926_ra01_locate_road/spawn_check_40m.png`)
  showed asphalt everywhere, while the 60 m photo (`spawn_check_60m.png`) showed the pale section. The run's own
  20 m frames confirm it.
- **Why:** Unreal draws a simplified far-distance version of the road mesh/material; its colour differs.
- **What still holds:** the Husky vibrates about 3.8× more on the north-west section (a different road piece with
  rougher collision, possibly potholes). **What is withdrawn:** "gravel vs asphalt" and "a surface that looks
  different from above". From the capture height the difference is at most subtle (potholes, debris). So this is
  not the clear visual+physical positive control it was described as.
