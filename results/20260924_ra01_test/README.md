# 20260924_ra01_test — Rural Australia Example_01, asphalt → gravel single run

> **2026-09-26: the "gravel" section is asphalt that looks pale only from >= ~50 m; at the drone's 20 m capture height both sections look like dark asphalt. The vibration difference is real; the visual difference is at most subtle. See Correction 2 in RESULTS.md.**

**Date:** 2026-09-24 · **Status: one exploratory run; promising, not established.** No dataset was built and no
model was trained. Full write-up: [RESULTS.md](RESULTS.md).

## What was run

One 22 m straight drive at 0.9 m/s from asphalt onto a gravel road (heading −48.2°) on the Fab map Rural
Australia `Example_01`, UE 5.4.4 Play-In-Editor (the user pressed Play), HERCULES `ue54` @ `61a7a481`. The drone
was put on station automatically at 20 m AGL, 4 m lead. Capture:
`experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture/`; survey:
`experiments/20260924_ra01_survey/C/`.

## Headline numbers (copied from RESULTS.md / check.json)

- Every gate passed: 60.1 genuine IMU updates/s; ground speed 0.852 vs 0.86 m/s reported; drone tilt p95 3.91°;
  100 % of frames in the height band; Husky in 22 of 22 frames; 10,726 IMU rows.
- Vibration by surface (Mz = ln(1 + 1–15 Hz band power)):

| Segment | IMU updates | acc-z std (m/s²) | Mz |
|---|---|---|---|
| asphalt 1–7 m | 417 | 0.022 | 0.00039 |
| gravel road 9–21 m | 834 | 0.086 | 0.00249 |

Gravel gives about 4× the vertical-acceleration std and, with the dataset label method, **3.8× the Mz** of asphalt (the 6× in the original write-up used a fixed 128-sample Welch window — see the Correction in RESULTS.md). **Limits (write-up):** one run,
one transition; surface is confounded with position and time into the run; magnitudes are small (Mz ~10⁻³);
the gravel segment includes the final stop window. A reverse run and repeats are needed before calling the
effect real.

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | write-up |
| `check.json` | gate check with per-segment and 2 m window statistics; identical to the capture's `check.json` as committed in git |
| `survey_60m.png` | the 60 m survey image (byte-identical to `experiments/20260924_ra01_survey/C/top_scene.png`) |

All files tracked in git.

**Note (2026-09-25):** a test run of the new `scripts/check_capture.py` briefly rewrote the capture's own
`check.json`. That was reverted, so the committed file is the original again, and `check_capture.py` no longer
overwrites an existing `check.json` (re-checks go to `check_<stamp>.json`; `--overwrite` replaces). The re-checks
showed that the Mz ratio depends on the Welch segment length: 6.6× at 128 samples, 3.8× at the label default
min(256, n). See the Correction section in RESULTS.md. Gravel > asphalt holds either way.
