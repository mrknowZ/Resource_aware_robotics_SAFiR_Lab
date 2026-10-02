# W5 drone registration: level vs tilt-aware projection (bumper fiducial, independent test)

Error = ground point of the detected Husky bumper (mapped with each homography) minus the Husky pose at the
image time (m). Same frames for every column. Frames whose error exceeds 5 m under EVERY projection are
detector failures (another yellow object) and are excluded (count given). `level_plane` = the projection of
every earlier dataset; `tilt_track` = the W5 `*_tiltreg` datasets. Produced by
`scripts/drone_tilt_registration_check.py` + `aggregate_tiltcheck.py`.

## All detected frames of the dataset runs

| set | n (det. fail) | level_plane med / p90 / p95 / max | level_track med / p90 / p95 / max | tilt_plane med / p90 / p95 / max | tilt_track med / p90 / p95 / max |
|---|---|---|---|---|---|
| Region A seed0 | 390 (0) | 0.39 / 1.68 / 2.27 / 3.07 | 0.38 / 1.63 / 2.27 / 3.15 | 0.37 / 1.14 / 1.32 / 1.96 | 0.34 / 1.09 / 1.31 / 1.86 |
| Region A held-out | 222 (0) | 0.38 / 1.73 / 2.19 / 3.02 | 0.37 / 1.69 / 2.10 / 3.04 | 0.39 / 1.06 / 1.16 / 1.58 | 0.36 / 1.05 / 1.13 / 1.59 |
| Location A | 216 (0) | 0.43 / 1.80 / 2.24 / 2.68 | 0.42 / 1.75 / 2.29 / 2.68 | 0.41 / 1.07 / 1.40 / 1.86 | 0.39 / 1.04 / 1.36 / 1.82 |
| Location C | 189 (0) | 0.46 / 2.16 / 2.59 / 3.84 | 0.41 / 2.22 / 2.66 / 3.87 | 0.37 / 1.10 / 1.25 / 3.84 | 0.38 / 1.12 / 1.24 / 3.87 |
| Location D (4 runs) | 115 (2) | 0.37 / 1.38 / 2.60 / 2.93 | 0.37 / 1.37 / 2.60 / 2.93 | 0.34 / 1.07 / 1.18 / 2.20 | 0.34 / 1.07 / 1.18 / 2.20 |

## Patch-source frames, one row per sample of the LEVEL dataset (as pc_registration_check)

| set | n (det. fail) | level_plane med / p90 / p95 / max | level_track med / p90 / p95 / max | tilt_plane med / p90 / p95 / max | tilt_track med / p90 / p95 / max |
|---|---|---|---|---|---|
| Region A seed0 | 949 (0) | 0.40 / 1.89 / 2.34 / 2.70 | 0.39 / 1.82 / 2.31 / 2.70 | 0.37 / 1.15 / 1.38 / 1.96 | 0.35 / 1.10 / 1.41 / 1.86 |
| Region A held-out | 552 (0) | 0.38 / 1.83 / 2.26 / 3.02 | 0.37 / 1.81 / 2.25 / 3.04 | 0.38 / 1.06 / 1.21 / 1.58 | 0.36 / 1.05 / 1.14 / 1.59 |
| Location A | 508 (0) | 0.45 / 1.82 / 2.25 / 2.68 | 0.43 / 1.74 / 2.29 / 2.68 | 0.41 / 1.12 / 1.49 / 1.86 | 0.39 / 1.11 / 1.38 / 1.82 |
| Location C | 429 (0) | 0.52 / 2.48 / 2.80 / 3.84 | 0.50 / 2.45 / 2.86 / 3.87 | 0.41 / 1.14 / 1.44 / 3.84 | 0.40 / 1.17 / 1.39 / 3.87 |
| Location D (4 runs) | 282 (4) | 0.33 / 1.60 / 2.68 / 2.93 | 0.33 / 1.61 / 2.68 / 2.93 | 0.32 / 1.09 / 1.78 / 2.20 | 0.32 / 1.09 / 1.78 / 2.20 |

## Frames with drone tilt > 3 deg

| set | n (det. fail) | level_plane med / p90 / p95 / max | level_track med / p90 / p95 / max | tilt_plane med / p90 / p95 / max | tilt_track med / p90 / p95 / max |
|---|---|---|---|---|---|
| Region A seed0 | 72 (0) | 1.38 / 2.54 / 2.68 / 3.07 | 1.28 / 2.60 / 2.67 / 3.15 | 0.83 / 1.17 / 1.35 / 1.73 | 0.84 / 1.19 / 1.30 / 1.69 |
| Region A held-out | 43 (0) | 1.20 / 2.41 / 2.52 / 3.02 | 1.16 / 2.41 / 2.52 / 3.04 | 0.85 / 1.08 / 1.15 / 1.57 | 0.85 / 1.11 / 1.15 / 1.59 |
| Location A | 40 (0) | 0.95 / 2.51 / 2.59 / 2.68 | 0.89 / 2.41 / 2.59 / 2.68 | 0.87 / 1.22 / 1.48 / 1.86 | 0.87 / 1.24 / 1.42 / 1.82 |
| Location C | 34 (0) | 1.74 / 2.92 / 3.16 / 3.36 | 1.74 / 2.93 / 3.20 / 3.40 | 0.96 / 1.20 / 1.27 / 1.55 | 0.97 / 1.22 / 1.26 / 1.52 |
| Location D (4 runs) | 22 (2) | 1.12 / 2.57 / 2.67 / 2.88 | 1.12 / 2.57 / 2.67 / 2.88 | 0.74 / 1.04 / 1.08 / 1.09 | 0.74 / 1.04 / 1.08 / 1.09 |

## Frames with drone tilt <= 1 deg

| set | n (det. fail) | level_plane med / p90 / p95 / max | level_track med / p90 / p95 / max | tilt_plane med / p90 / p95 / max | tilt_track med / p90 / p95 / max |
|---|---|---|---|---|---|
| Region A seed0 | 195 (0) | 0.26 / 0.62 / 0.88 / 1.94 | 0.26 / 0.59 / 0.85 / 1.89 | 0.31 / 0.64 / 1.10 / 1.65 | 0.29 / 0.57 / 1.06 / 1.60 |
| Region A held-out | 111 (0) | 0.28 / 0.60 / 0.88 / 1.85 | 0.28 / 0.66 / 0.88 / 1.81 | 0.30 / 0.67 / 1.07 / 1.58 | 0.31 / 0.67 / 1.01 / 1.54 |
| Location A | 108 (0) | 0.32 / 0.73 / 1.05 / 1.86 | 0.30 / 0.69 / 1.02 / 1.80 | 0.32 / 0.76 / 1.10 / 1.59 | 0.29 / 0.71 / 1.00 / 1.57 |
| Location C | 86 (0) | 0.27 / 0.65 / 0.79 / 3.84 | 0.26 / 0.66 / 0.95 / 3.87 | 0.28 / 0.52 / 0.77 / 3.84 | 0.29 / 0.52 / 0.97 / 3.87 |
| Location D (4 runs) | 66 (0) | 0.18 / 0.50 / 0.70 / 1.40 | 0.18 / 0.50 / 0.69 / 1.40 | 0.29 / 0.43 / 0.98 / 1.32 | 0.29 / 0.43 / 0.98 / 1.31 |

## Systematic offset (mean along-track / lateral error in the Husky frame, all frames)

| set | level_plane | level_track | tilt_plane | tilt_track |
|---|---|---|---|---|
| Region A seed0 | -0.22 / +0.02 | -0.20 / +0.02 | -0.16 / +0.00 | -0.15 / +0.00 |
| Region A held-out | -0.21 / +0.01 | -0.18 / +0.01 | -0.15 / +0.02 | -0.13 / +0.02 |
| Location A | -0.19 / +0.01 | -0.18 / +0.01 | -0.10 / +0.02 | -0.09 / +0.02 |
| Location C | -0.16 / -0.00 | -0.19 / -0.00 | -0.11 / +0.00 | -0.14 / +0.00 |
| Location D (4 runs) | -0.24 / +0.03 | -0.24 / +0.03 | -0.17 / +0.03 | -0.17 / +0.03 |

## Gimbal test: level error regressed on the shift the tilt model predicts (slope 1 = body-fixed camera, 0 = gimbal)

| set | along slope (r) | lateral slope (r) |
|---|---|---|
| Region A seed0 | 0.82 (0.68) | 1.10 (0.83) |
| Region A held-out | 0.74 (0.67) | 1.16 (0.90) |
| Location A | 0.80 (0.69) | 1.38 (0.86) |
| Location C | 0.98 (0.77) | 1.16 (0.67) |
| Location D (4 runs) | 0.78 (0.65) | 1.29 (0.92) |

## Time alignment (diagnostic only; NOT used to build)

Drone pose rows are logged after each image: Region A seed0: +0.237 s (0.223-0.286), previous row 1.00 s before; Region A held-out: +0.236 s (0.224-0.277), previous row 1.00 s before; Location A: +0.240 s (0.227-0.284), previous row 1.00 s before; Location C: +0.237 s (0.223-0.282), previous row 1.00 s before; Location D (4 runs): +0.236 s (0.223-0.271), previous row 0.99 s before.

Median tilt_track error when the drone pose (position + attitude) or the attitude alone is evaluated at image time + delta:

| set | -0.40 | -0.20 | -0.10 | +0.00 | +0.10 | +0.20 | +0.30 | +0.40 | nearest row (no interp.) med / p95 |
|---|---|---|---|---|---|---|---|---|---|
| Region A seed0 pose | 0.79 | 0.55 | 0.45 | 0.34 | 0.24 | 0.18 | 0.28 | 0.45 | 0.21 / 1.48 |
| Region A seed0 attitude only | 0.59 | 0.51 | 0.42 | 0.34 | 0.31 | 0.29 | 0.30 | 0.32 | |
| Region A held-out pose | 0.81 | 0.57 | 0.47 | 0.36 | 0.29 | 0.25 | 0.32 | 0.45 | 0.25 / 1.53 |
| Region A held-out attitude only | 0.59 | 0.51 | 0.42 | 0.36 | 0.31 | 0.31 | 0.31 | 0.35 | |
| Location A pose | 0.78 | 0.57 | 0.49 | 0.39 | 0.30 | 0.26 | 0.35 | 0.49 | 0.25 / 1.48 |
| Location A attitude only | 0.60 | 0.54 | 0.45 | 0.39 | 0.34 | 0.33 | 0.34 | 0.36 | |
| Location C pose | 0.85 | 0.62 | 0.52 | 0.39 | 0.28 | 0.25 | 0.37 | 0.53 | 0.25 / 1.57 |
| Location C attitude only | 0.66 | 0.53 | 0.45 | 0.39 | 0.33 | 0.30 | 0.32 | 0.37 | |
| Location D (4 runs) pose | 0.75 | 0.52 | 0.42 | 0.35 | 0.21 | 0.16 | 0.24 | 0.43 | 0.17 / 1.59 |
| Location D (4 runs) attitude only | 0.61 | 0.46 | 0.41 | 0.35 | 0.29 | 0.29 | 0.28 | 0.30 | |
