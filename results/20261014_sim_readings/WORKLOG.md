# WORKLOG — supervisor I/O readings in simulation (2026-10-14)

Plan: `~/.claude/plans/glittery-cooking-pizza.md` (approved by the user 2026-10-14). Domain: **sim** (HERCULES UE 5.4,
Rural Australia RA01, simulated Husky). Nothing here is a Jackal result.

| Step | Status | Evidence |
|---|---|---|
| 1. Resource logger `scripts/resource_logger.py` | done | 4 tests pass (`scripts/tests/test_resource_logger.py`); a 4 s live sample wrote 4 rows (CPU, RAM, GPU util/mem/temp/power, CPU Tctl) |
| 2. Drive set (`specs.json`, `drive_set.sh`) | done | 36 drives = 2 locations (seed4 lanes E 5/8/11 southbound; C lanes N −88/−85/−82 eastbound) × 3 speeds (0.5/0.7/0.85 m/s, governor ≈ 0.85) × 2 repeats; dry run prints 18 commands per location |
| 2b. Simulated battery (user request 2026-10-14) | done | Husky A200 chosen by the user. `ml/energy/drive_power.py` gives drive power from the motion: rolling resistance, grade, acceleration and skid-steer turning, using the A200 manual (50 kg, wheelbase 0.512 m, track 0.555 m) and literature surface constants. `ml/energy/battery.py` HUSKY_A200 got a generic SLA OCV table and 60 W idle (8 h standby). `scripts/sim_battery.py` writes `Husky1/battery_model.{csv,json}` with status "modelled". 18 tests pass. On the 10-07 capture `ta_s4_l06_v09_01` at about 0.9 m/s, electrical power is smooth 87 W, fine gravel 121 W, coarse rock 166 W (A200 rated 3 h average is about 160 W) |
| 2c. Map: Brushify Woodland (user choice 2026-10-14) | waiting | replaces the RA01 tracks for the first set; needs a test start, PlayerStart check, survey and lane choice |
| 3. Pilot drive, then the full set | waiting | needs: the Unreal editor closed (it held the GPU at ~90 %), GPU_HOLD, `rae sim australia`, the user's go-ahead |
| 4. Labels + resource join | not started | |
| 5. Check values, RESULTS.md | not started | |

## Commands
```bash
bash results/20261014_sim_readings/drive_set.sh seed4                       # dry run
bash results/20261014_sim_readings/drive_set.sh --go seed4 sr_seed4_l1_v050_r1   # pilot drive
bash results/20261014_sim_readings/drive_set.sh --go seed4                  # 18 drives at seed4
bash results/20261014_sim_readings/drive_set.sh --go C                      # 18 drives at location C
```
Each run rebuilds that location's track and checks that the objects match the earlier layout before driving.
