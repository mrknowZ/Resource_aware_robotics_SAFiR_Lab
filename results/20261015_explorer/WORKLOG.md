# WORKLOG — resource-aware explorer (SIMULATION, 2026-10-15)
| Step | Status | Evidence |
|---|---|---|
| World map | done | `build_world.py` → `world.npz`: surface classes + elevation from the survey depth (trees removed); vs driven pose height RMSE 4–8 cm, corr 0.997 on sloped lanes (`world_validation.json`) |
| D1 Grid + frontiers | done | `ml/exploration/world.py`, `frontier.py`; synthetic tests |
| D2 Utility, risk gate, return reserve | done | `ml/exploration/planner.py`, `explorer.py`; 5 tests pass (B1 enters water, B3 does not; B4 keeps the reserve) |
| D3 Protocol | frozen | `PROTOCOL.md`, commit 31eea7c4 |
| D4 Offline comparison | done | `run_offline.py` → 48 missions; B4 returns 16/16, B1 water in 11/16; `RESULTS.md`, `fig_paths_L8_60kJ.png` (rerun of L8 60 kJ matches missions.json) |
| D5 Live HERCULES runs | skipped (user decision 2026-10-15) | not done; stated in RESULTS.md limits |
| D6 Results | done | `RESULTS.md` |
