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

## Run 2 (look-ahead 3.0 m, amendment A2) — 12 drives 23:57–00:14 UTC, `runs/20261006_235744_step6_la3.0/`
No stall, no collision. Path error max 0.22 m (fast) and 1.6–2.3 m (planned paths). The planned drives fail the
speed gate (1.38–1.43 m/s vs 1.18–1.29 allowed: overspeed downhill without braking); kept, as pre-registered.

| Path | Driven length | Mean T (s) | Measured ∫Mz (mean) | Mean LiDAR d_min | Planner prediction (L, ∫Mz, d_min) |
|---|---|---|---|---|---|
| fast | 33.3 | 38.0 | 18.72 / 24.88 / 23.68 (22.43) | 3.36 m | 33.5, 20.58, 3.0 |
| balanced | 38.2 | 28.4 | 4.66 / 4.85 / 4.54 (4.68) | 3.01 m | 38.5, 13.96, 3.0 |
| vibration_safe | 40.9 | 29.4 | 1.31 / 1.42 / 1.50 (1.41) | 2.77 m | 40.8, 13.09, 2.5 |
| vibration_close | 43.3 | 33.2 | 1.97 / 1.72 / 1.56 (1.75) | 1.64 m | 42.4, 11.83, 1.03 |

- **H1 time: FAIL.** Order of mean T: balanced < vibration_safe < vibration_close < fast. The shortest path is the
  slowest: rock slows the Husky, while the smooth detours run at up to 1.4 m/s. The planner's time model
  (length / v_ref, speed ratio 1 everywhere) is wrong on rough ground — the learned speed-ratio head is needed.
- **H2 vibration: PASS in all 3 rounds** (balanced −79 %, vibration_safe −94 %, vibration_close −92 % vs fast).
- **H3 clearance: PASS** (vibration_close 1.64 m vs vibration_safe 2.77 m; difference 1.14 m ≥ 0.5 m).
- **H4 trade-off:** vibration_close is dominated by vibration_safe (slower, more vibration, closer to obstacles),
  although the planner predicted it to have the least vibration (11.83 vs 13.09). balanced and vibration_safe trade
  1 s against 3.3 Mz·m; fast is dominated on time and vibration and better only on clearance.
- The cost map over-predicts off-strip vibration ≈ 3–9× on the detours (predicted ∫Mz 12–14 vs measured 1.4–4.7), but
  it ranks fast ≫ balanced > the detours correctly.

**Conclusion (simulation, one layout, 3 drives per path, no CI):** the multi-objective planner's vibration and clearance
trade-offs hold when driven; its time model does not. Next: replace the constant speed ratio by the trajectory model's
learned speed-ratio head (and a stall probability) before a time-weighted test.
