# WORKLOG — supervisor I/O readings in simulation (2026-10-14)

Plan: `~/.claude/plans/glittery-cooking-pizza.md` (approved by the user 2026-10-14). Domain: **sim** (HERCULES UE 5.4,
Rural Australia RA01, simulated Husky). Nothing here is a Jackal result.

| Step | Status | Evidence |
|---|---|---|
| 1. Resource logger `scripts/resource_logger.py` | done | 4 tests pass (`scripts/tests/test_resource_logger.py`); a 4 s live sample wrote 4 rows (CPU, RAM, GPU util/mem/temp/power, CPU Tctl) |
| 2. Drive set (`specs.json`, `drive_set.sh`) | done | 36 drives = 2 locations (seed4 lanes E 5/8/11 southbound; C lanes N −88/−85/−82 eastbound) × 3 speeds (0.5/0.7/0.85 m/s, governor ≈ 0.85) × 2 repeats; dry run prints 18 commands per location |
| 2b. Simulated battery (user request 2026-10-14) | done | Husky A200 chosen by the user. `ml/energy/drive_power.py` gives drive power from the motion: rolling resistance, grade, acceleration and skid-steer turning, using the A200 manual (50 kg, wheelbase 0.512 m, track 0.555 m) and literature surface constants. `ml/energy/battery.py` HUSKY_A200 got a generic SLA OCV table and 60 W idle (8 h standby). `scripts/sim_battery.py` writes `Husky1/battery_model.{csv,json}` with status "modelled". 18 tests pass. On the 10-07 capture `ta_s4_l06_v09_01` at about 0.9 m/s, electrical power is smooth 87 W, fine gravel 121 W, coarse rock 166 W (A200 rated 3 h average is about 160 W) |
| 2c. Map: Brushify Woodland (user choice 2026-10-14) | BLOCKED: closed canopy + fog, no ground visible from the drone (5 survey points). Lake_Showcase tested instead: open ground at C/E/W, IMU 60.6/s; awaiting user choice | replaces the RA01 tracks for the first set; needs a test start, PlayerStart check, survey and lane choice |
| A3 Survey (Lake_Showcase, user choice) | done | 80 m survey at C and ±100 m N/S/E/W; C/E/W show open ground, N/S are lake (`experiments/20261014_lake_survey/`) |
| A4 Lanes | done | Planning grids via `plan_routes_from_topview.py --ground local` (`.venv-terrain`, which has scipy). `search_routes.py` gave 59 candidates; `lake/build_surface_map.py` kept 43 that are ≥ 3 m from water. Chosen: L1–L3 east, L4–L6 west, 25–28 m; only L1 crosses sand (17 %), the rest are grass. Lesson: depth treats the lake as flat free ground, so water must be masked |
| A5 Surface map | done (user approved 2026-10-14) | `lake/surface_map_preview.png`: colour heuristic (water / sand / grass / tree from depth). Brown streaks in the lake are depth artefacts (lanes never go there) |
| A6 Drive script | done | `lake/specs.json` (36 drives: 6 lanes × 0.5/0.7/0.85 m/s × 2 repeats), `lake/drive_set.sh` (waypoint lanes, teleport placement, pure pursuit steer kp 3 / look-ahead 3 m, resource logger). `build_surface_map.py layout` wrote `lake/layout/` with 8 lane-aligned surface strips and 6 paths. Dry run prints 36 commands |
| A7 Pilot `lk_L1_v070_r1` | done (user "go" 2026-10-14) | `experiments/20261014_214210_lk_L1_v070_r101_capture`: no gate failures; 27.7 m; ground speed 0.718 m/s (target 0.7); IMU 62.1/s; tilt p95 4.3°; drone in band 100 %, in frame 100 %. Labels (`lake/pilot_labels/`): 11 windows, sand → grass, grade −0.4° … +8.8° (uphill), Mz 0.005–0.039, d_min 10–15 m, area_new 27–137 m² (554 in the first window, the first view). Modelled battery 6658 J in 41 s (≈ 162 W). Resources 107 rows: GPU 87 %, CPU 20 %, GPU max 63 °C |
| A8 Full set (35 more drives) | done | `lake/runs/20261015_014352/` (35 manifest rows, 0 missing) + pilot run = 36 drives. **9 fail the speed gate** (ground vs reported speed), kept and flagged: all 6 on L6 (downhill −4.2 %: the Husky runs away to ≈ 1.35 m/s, because the governor only cuts torque and brake gain is 0), both L2 v0.5 (0.59 vs 0.52), and L4 v0.7 r2. Lane grades from poses: L1 +8.5 %, L2 +6.3 %, L4 −0.3 %, L6 −4.2 %. Drone follower restarted | needs: the Unreal editor closed (it held the GPU at ~90 %), GPU_HOLD, `rae sim australia`, the user's go-ahead |
| B1 Outcomes | done | `lake/labels/` (36 drives, 390 segments, 2.5 m) |
| B2 Battery model | done | `Husky1/battery_model.{csv,json}` in all 36 captures (modelled) |
| B3 Join | done | `lake/readings_segments.csv` (390 rows), `lake/readings_drives.csv` (36). Capture folders start 6–16 s before logging (drone positioning), consistent with no sim/Unix clock drift |
| B4 Integrity | done, **2 problems** | (1) **Target speed not held except uphill.** Mean cruise v_real for v_ref 0.5/0.7/0.85: L1 (+5.4°) 0.55/0.73/0.86; L2 (+3.3°) 0.67/0.76/0.89; flat L3–L5 0.94–1.22 for every target; L6 (−2.4°) 1.36–1.38. Cause: no working brake (known, `docs/knowledge_base/capture.md`, simulator.md). (2) **Cruise windows are all grass**: sand appears only in start windows. Other outputs are nonconstant (Mz 0.001–0.70, Mω 0.02–0.40, tilt 2.4–18.9°, d_min 4.4–19.5 m, modelled P 60–250 W). 9 drives fail the speed gate (kept, flagged). No NaN, no stalls |
| 5. Check values, RESULTS.md | not started | |

## Commands
```bash
bash results/20261014_sim_readings/drive_set.sh seed4                       # dry run
bash results/20261014_sim_readings/drive_set.sh --go seed4 sr_seed4_l1_v050_r1   # pilot drive
bash results/20261014_sim_readings/drive_set.sh --go seed4                  # 18 drives at seed4
bash results/20261014_sim_readings/drive_set.sh --go C                      # 18 drives at location C
```
Each run rebuilds that location's track and checks that the objects match the earlier layout before driving.

## 2026-10-15: brake fix, sand lanes, re-run
| Step | Status | Evidence |
|---|---|---|
| Brake fix (user choice) | done | HERCULES54 `api-brake` a1d5f739 deployed (`brake_fix/`); controller `--api-brake --brake-kp 0.5`; test drives `experiments/20261015_01*_bt_*`: L6 downhill median 0.55 (was 1.36), L4 flat 0.55 (was 0.94), gates pass |
| Sand lanes (user choice) | done | L7, L8 along the beach, 100 % sand, ≥ 3 m from water (`lanes.json`, `layout/`) |
| Earlier outputs | kept | no-brake set moved to `runs_nobrake/`, `nobrake_labels/`, `nobrake_readings_*.csv`, `nobrake_pilot_labels/` |
| Re-run 48 drives | done | `lake/runs/20261015_053326/`: 48/48, 1 gate failure (L7 v0.7 r2). Speed held on all lanes (0.53/0.72/0.87). Labels in `labels/`, `readings_*.csv` (521 segments) |
| Integrity check | **problem** | brake chatter (≈ 12 on/off switches per second at 0.5/0.7 m/s) raises Mz 11× (L1 0.73 m/s: 0.0135 without brake vs 0.149 with brake). Vibration at 0.5/0.7 is invalid in this set; 0.85 m/s is fine. Knowledge base: simulator.md |
| Smooth-controller set | done | `lake/runs/20261015_082039/`: 48/48; speed held on all lanes; 3 gate failures (uphill slip at 0.5 m/s, kept) |
| Battery fix | done | 'sand' was missing from the drive-power table (used the 0.05 default); added Crr 0.12, μ_lat 0.5 (literature); test added; battery model re-run on all 48 |
| B5 RESULTS | done | `lake/RESULTS.md` |
