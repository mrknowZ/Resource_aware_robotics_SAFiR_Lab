# Step 6 — driven test of the multi-objective planner's trade-off (simulation, 2026-10-06)

Pre-registration: `PREREGISTRATION.md` (744e797, amendment A1 1543ad1 — track rebuilt and verified identical).
Run 1: 12 drives 22:59–23:15 UTC, manifest `runs/20261006_225927_step6/manifest.jsonl`; labels `labels/`; vibration
`analysis/DRIVES.md`. All 12 captured; vibration_close stalled in all 3 rounds; no collision recorded.

## Run 1 (look-ahead 1.5 m, as pre-registered)
| Path | Planned length | Driven length | Mean T (s) | Measured ∫Mz (3 drives, mean) | Mean LiDAR d_min |
|---|---|---|---|---|---|
| fast | 33.5 | 33.3 | 37.6 | 18.52 / 24.77 / 22.25 (21.85) | 3.32 m |
| balanced | 38.5 | 39.4 | 29.2 | 4.75 / 4.18 / 4.81 (4.58) | 3.52 m |
| vibration_safe | 40.8 | 43.4 | 35.3 | 1.36 / 3.24 / 1.55 (2.05) | 1.59 m |
| vibration_close | 42.4 | 13.4–14.4 (STALLED ×3) | 23.0 to stall | 0.38 / 0.33 / 0.38 (0.36, partial) | 1.58 m |

Pre-registered verdicts: **H1 time FAIL** (fast is the slowest; planned paths ran faster than the 0.85 m/s governor
downhill, close stalled). **H2 vibration PASS in all 3 rounds** (balanced −79 %, vibration_safe −91 % vs fast;
vibration_close only over its 13 m before the stall). **H3 clearance FAIL** (1.58 vs 1.59 m; neither path was followed).
**H4:** fast is dominated? No (lowest d_min risk is not lower); vibration_close is not a usable route (stalls).

## Why run 1 does not test the planner's choices
The planned drives left their paths by up to 2.7–3.7 m (straight drives 0.15–0.22 m). Trace of s6_vibration_close_04:
after the start the route crosses a mound (Husky z 0.24 → 0.64 m at E 16, N 13); downhill without braking (brake gain
0, as pre-registered) it reaches 1.64 m/s, swings wide to the east and stops at E 19.9, N 17.6 at the survey edge
beside an obstacle (one drive 26° tilt). The earlier planner drives on the same layout used look-ahead 3.0 m and stayed
within 0.45–0.50 m. The pre-registered look-ahead 1.5 m (copied from the trajectory capture set, tuned for 3 m circles)
is the cause. Run 1 therefore measures the controller, not the trade-off. → Amendment A2, run 2.
