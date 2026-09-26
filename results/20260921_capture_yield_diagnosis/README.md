# 20260921_capture_yield_diagnosis — why the archived captures yield so few samples

**Date:** 2026-09-21 · **Status: offline diagnosis (no simulator run).** Its planning recommendation ("1000
samples ≈ 19 minutes of gap-free driving") was superseded the same day by
`../20260921_aerial_imagery_has_no_signal/` ("more data cannot help" on this imagery). Its yield numbers were
measured before the per-vehicle frame fix and before clock evidence was required. Full write-up:
[RESULTS.md](RESULTS.md).

## What was asked and found

Could the 125-sample WP5 dataset be grown for free by importing the 12 unused full-rate (333.3 Hz IMU)
`*_autonomous_avoid_capture` runs?

- Funnel over 15 captures: 11 pass preflight → 10 import → **4** yield ≥ 1 sample → **3** yield ≥ 15.
- Imported as they stood: 138 samples instead of 125 (+10 %).
- **Controlling variable: pose-stream gaps.** Every capture with zero pose gaps > 0.3 s yields samples; every
  capture with gaps yields 13 or fewer. A label window needs ~2.3 s of continuously valid motion, so each
  dropout kills ~2 samples. The gaps are periodic (every 2.0–2.2 s, ~0.38 s long). Every capture from 20:12
  on 2026-09-20 onward has a gap-free pose stream (920 rows over 183.8 s at 5.005 Hz); what changed between
  20:07 and 20:12 was not recorded and is still unidentified.
- After recovering 4 more captures: **273 samples** (speed-variation threshold 0.25) or **167** (0.20).
- Speed-variation threshold sweep on the 4 continuous captures: 0.10 → 1, 0.15 (paper) → 23, 0.20 → 87,
  0.25 → 138, 0.30 → 157 samples.
- Refuted hypotheses: a higher pose rate causes rejections; ESCAPE manoeuvres fragment the drive.
- Note from the write-up: capture `20260920_112745` never moved (median speed 0.001 m/s).

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | write-up |
| `per_run_diagnosis.json` | per-capture diagnosis numbers |

All files tracked in git.
