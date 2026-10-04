# E5 G2 — bumper registration, gimballed drone (level projection) vs 2026-10-02 uncorrected

| loc | set | n frames (det. fail, no det.) | level_plane med / p90 / p95 / max | tilt>3deg level med / p95 (n) | along slope (r) | lateral slope (r) |
|---|---|---|---|---|---|---|
| D | E5 gimbal | 234 (0, 0) | 0.32 / 0.37 / 0.41 / 1.00 | 0.34 / 0.47 (44) | 0.05 (0.65) | -0.01 (-0.02) |
| D | 2026-10-02 uncorrected | 115 (2, 0) | 0.37 / 1.38 / 2.60 / 2.93 | 1.12 / 2.67 (22) | 0.78 (0.65) | 1.29 (0.92) |
| C | E5 gimbal | 200 (0, 0) | 0.29 / 0.50 / 0.55 / 1.00 | 0.31 / 0.65 (38) | 0.06 (0.33) | -0.01 (-0.02) |
| C | 2026-10-02 uncorrected | 189 (0, 0) | 0.46 / 2.16 / 2.59 / 3.84 | 1.74 / 3.16 (34) | 0.98 (0.77) | 1.16 (0.67) |
| A | E5 gimbal | 197 (0, 1) | 0.34 / 0.44 / 0.47 / 1.63 | 0.36 / 0.68 (33) | 0.06 (0.48) | -0.22 (-0.51) |
| A | 2026-10-02 uncorrected | 216 (0, 2) | 0.43 / 1.80 / 2.24 / 2.68 | 0.95 / 2.59 (40) | 0.80 (0.69) | 1.38 (0.86) |

**G2** p95 <= 1.4 m: {'D': True, 'C': True, 'A': True}; |slopes| < 0.3: {'D': True, 'C': True, 'A': True}; holds: **True**

Patch-source frames (one row per sample of the level dataset), level_plane med / p95:
- D E5 gimbal: n 575 med 0.32 p95 0.39 max 1.00
- D 2026-10-02 uncorrected: n 282 med 0.33 p95 2.68 max 2.93
- C E5 gimbal: n 440 med 0.29 p95 0.55 max 1.00
- C 2026-10-02 uncorrected: n 429 med 0.52 p95 2.80 max 3.84
- A E5 gimbal: n 440 med 0.35 p95 0.47 max 0.59
- A 2026-10-02 uncorrected: n 508 med 0.45 p95 2.25 max 2.68

Drone BODY tilt at the image time (interpolated pose log): median / p90 / max deg:
- D E5 gimbal: 0.90 / 3.68 / 5.87
- D 2026-10-02 uncorrected: 0.86 / 3.77 / 5.49
- C E5 gimbal: 1.15 / 3.90 / 5.66
- C 2026-10-02 uncorrected: 1.10 / 4.11 / 6.25
- A E5 gimbal: 1.05 / 3.68 / 8.02
- A 2026-10-02 uncorrected: 1.03 / 3.94 / 5.99

tilt_plane / tilt_track columns (in the JSON) are NOT meaningful for gimballed images: they apply the drone body attitude to a camera that is already nadir (double correction).
