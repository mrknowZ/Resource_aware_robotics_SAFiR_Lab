# Data pipeline (import, labels, patches)

### The Husky IMU is really ~40–55 Hz, not 333 Hz
- **Cause:** kinematics update once per rendered frame; 85–90% of 333 Hz samples repeat.
- **Fix:** rebuild the IMU from genuine (changed) samples on a uniform 100 Hz grid, never bridging gaps > 50 ms — `--imu-updates-resample-hz 100` in `scripts/import_scripted_capture.py`. Label band **1–15 Hz** (paper: 1–30 Hz, not representable here). Gate: ≥ 33 genuine updates/s.
- **Note:** update rate depends on location (R12 road: ~32/s three times).

### Drone poses sit 0.6–1.25 s apart
- **Cause:** logged once per image.
- **Fix:** drone-only bracket limit 1.3 s (`--drone-max-pose-gap-s`); held-out interpolation error at 1.26 s: median 3.2 cm, p95 14.6 cm. Unbracketed frames are skipped and listed in `images_skipped.json`.

### Robot inside 5 m patches
- **Cause:** clearance 3.5 m was measured for 2 m patches.
- **Fix:** clearance = patch/2 + 2.5 m → 5.0 m for 5 m patches. Always check with the dark-blob scan + contact sheet.

### Dataset building
- `scripts/build_route_dataset.py OUT --settings SNAPSHOT --capture DIR:RUN:TERRAIN[:SETTINGS]` — per-capture settings snapshot, clock reference, acceptance checks written to `acceptance.json`. Outputs go to `datasets/`.
- Samples are lost mainly to speed variation > ±20% in the 2.8 s window and to run ends; longer routes (≥ 30 m) roughly double yield.
